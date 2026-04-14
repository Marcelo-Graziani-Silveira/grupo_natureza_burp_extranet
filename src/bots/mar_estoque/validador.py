"""
Pos-load MAR Estoque: conferencias entre CSVs em tratado/tratado_completo e rawdata.

Regras principais:
- extranet_mar_estoque_completo: linhas no CSV (estoque_completo*.csv) = COUNT no banco
  para o mesmo arquivo_origem; sem data_lancamento corrompida (1970/197001); sku/pdv preenchidos.
- extranet_mar_estoque: todo SKU do consolidado (estoque_consolidado*.csv) existe na tabela
  resumo (chave sku).

Uso:
  py -m bots.mar_estoque.validador
  py -m bots.mar_estoque.validador 2026-03-06

Sem argumento: data de referencia = hoje (America/Sao_Paulo), alinhado ao criterio
dt_carga::date no _completo e ao list_file_today do load.

IMPORTANTE: rode o validador no MESMO DIA em que rodou o load (logo apos E->T->L).
Os arquivos sao encontrados com o mesmo criterio de modificacao do dia (list_file_today); em outro dia o CSV pode nao aparecer e a validacao fica incompleta.
"""
from __future__ import annotations

import os
import sys
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor

from utils.file_interactions import list_file_today
from utils.path import get_creds_from_json, setup_download_paths

TZ = ZoneInfo("America/Sao_Paulo")
TABELA_RESUMO = "rawdata.extranet_mar_estoque"
TABELA_COMPLETO = "rawdata.extranet_mar_estoque_completo"


def _parse_data_ref(arg: str | None) -> date:
    if not arg:
        return datetime.now(TZ).date()
    s = arg.strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise SystemExit(f"Data invalida: {arg!r}")


def _read_csv_semicolon(path: str) -> pd.DataFrame:
    return pd.read_csv(path, sep=";", encoding="utf-8", dtype=str, keep_default_na=False)


def _validar_completo(cur, path_csv: str, d: date) -> dict:
    nome = os.path.basename(path_csv)
    df = _read_csv_semicolon(path_csv)
    n_csv = len(df)

    cur.execute(
        f"""
        SELECT COUNT(*)::bigint AS n
        FROM {TABELA_COMPLETO}
        WHERE arquivo_origem = %s AND (dt_carga AT TIME ZONE 'America/Sao_Paulo')::date = %s
        """,
        (nome, d),
    )
    n_db = int(cur.fetchone()["n"])

    cur.execute(
        f"""
        SELECT COUNT(*)::bigint AS n
        FROM {TABELA_COMPLETO}
        WHERE arquivo_origem = %s
          AND (dt_carga AT TIME ZONE 'America/Sao_Paulo')::date = %s
          AND (
 data_lancamento LIKE '1970%%'
             OR data_lancamento = '197001'
             OR data_desativacao LIKE '1970%%'
             OR data_desativacao = '197001'
          )
        """,
        (nome, d),
    )
    n_datas_ruins = int(cur.fetchone()["n"])

    cur.execute(
        f"""
        SELECT COUNT(*)::bigint AS n
        FROM {TABELA_COMPLETO}
        WHERE arquivo_origem = %s
          AND (dt_carga AT TIME ZONE 'America/Sao_Paulo')::date = %s
          AND (sku IS NULL OR TRIM(sku::text) = '' OR pdv IS NULL OR TRIM(pdv::text) = '')
        """,
        (nome, d),
    )
    n_chave_vazia = int(cur.fetchone()["n"])

    ok = n_csv == n_db and n_datas_ruins == 0 and n_chave_vazia == 0
    return {
        "t": TABELA_COMPLETO,
        "arq": nome,
        "ok": ok,
        "linhas_csv": n_csv,
        "linhas_db": n_db,
        "datas_corrompidas_db": n_datas_ruins,
        "sku_ou_pdv_vazio_db": n_chave_vazia,
    }


def _norm_sku_text(s: str) -> str:
    s = s.strip()
    if s.isdigit():
        return str(int(s))
    return s


def _skus_consolidado(df: pd.DataFrame) -> set[str]:
    col = "sku" if "sku" in df.columns else "SKU" if "SKU" in df.columns else None
    if not col:
        return set()
    s = df[col].astype(str).str.strip()
    s = s[(s != "") & (s.str.lower() != "nan")]
    return {_norm_sku_text(x) for x in s}


def _validar_resumo(cur, path_csv: str) -> dict:
    nome = os.path.basename(path_csv)
    df = _read_csv_semicolon(path_csv)
    skus = _skus_consolidado(df)
    if not skus:
        return {
            "t": TABELA_RESUMO,
            "arq": nome,
            "ok": False,
            "erro": "coluna sku/SKU ausente ou vazia no CSV",
        }

    cur.execute(
        f"""
        SELECT sku::text AS sku
        FROM {TABELA_RESUMO}
        WHERE sku::text = ANY(%s)
        """,
        (list(skus),),
    )
    no_banco = {_norm_sku_text(str(r["sku"])) for r in cur.fetchall()}
    faltando = skus - no_banco
    ok = len(faltando) == 0
    return {
        "t": TABELA_RESUMO,
        "arq": nome,
        "ok": ok,
        "skus_no_csv": len(skus),
        "skus_encontrados_db": len(no_banco),
        "skus_faltando_no_db": len(faltando),
        "amostra_faltando": sorted(faltando)[:20],
    }


def run(d: date) -> bool:
    path = setup_download_paths(subdirname="mar_estoque", extradirs=["tratado_completo"])
    dir_tratado = path["tratado"]
    dir_completo = path["tratado_completo"]

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    ok_all = True
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        print(f"=== Validacao MAR Estoque | dt_carga::date (Sao Paulo) = {d} ===")

        # --- Completo: arquivos do dia (mesmo criterio do load) ---
        rows_completo: list[dict] = []
        for p in list_file_today(dir_completo):
            if not str(p).lower().endswith(".csv"):
                continue
            base = os.path.basename(p)
            if not base.lower().startswith("estoque_completo"):
                continue
            rows_completo.append(_validar_completo(cur, p, d))

        if not rows_completo:
            print("Nenhum estoque_completo*.csv modificado hoje em tratado_completo.")
        for row in rows_completo:
            extra = " ".join(
                f"{k}={v}"
                for k, v in row.items()
                if k not in ("t", "arq", "ok")
            )
            print(f"[{'OK' if row['ok'] else 'FALHA'}] {row['t']} | {row['arq']} | {extra}")
            if not row["ok"]:
                ok_all = False

        # --- Resumo: consolidado do dia ---
        rows_resumo: list[dict] = []
        for p in list_file_today(dir_tratado):
            if not str(p).lower().endswith(".csv"):
                continue
            base = os.path.basename(p)
            if not base.lower().startswith("estoque_consolidado"):
                continue
            rows_resumo.append(_validar_resumo(cur, p))

        if not rows_resumo:
            print("Nenhum estoque_consolidado*.csv modificado hoje em tratado.")
        for row in rows_resumo:
            if "erro" in row:
                print(f"[FALHA] {row['t']} | {row['arq']} | erro={row['erro']}")
                ok_all = False
                continue
            amostra = row.pop("amostra_faltando", [])
            extra = " ".join(f"{k}={v}" for k, v in row.items() if k not in ("t", "arq", "ok"))
            if amostra:
                extra += f" amostra_faltando={amostra}"
            print(f"[{'OK' if row['ok'] else 'FALHA'}] {row['t']} | {row['arq']} | {extra}")
            if not row["ok"]:
                ok_all = False

        return ok_all
    finally:
        conn.close()


if __name__ == "__main__":
    dr = _parse_data_ref(sys.argv[1] if len(sys.argv) > 1 else None)
    sys.exit(0 if run(dr) else 1)
