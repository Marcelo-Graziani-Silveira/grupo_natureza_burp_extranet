"""
Pos-load MAR Reposicao: CSV em tratado (list_file_today, mesmo criterio do load) vs rawdata.extranet_mar_reposicao.

Regras por arquivo (arquivo_origem + dt_carga no fuso America/Sao_Paulo):
- Contagem de linhas do CSV = COUNT(*) no banco para o mesmo arquivo_origem e data de carga.
- sku obrigatorio (NOT NULL no DDL) no CSV e no lote no banco.
- Sem duplicidade de (pdv, sku) no lote (apos normalizar pdv/sku vazios).
- Opcional: datas corrompidas em data_lancamento / data_desativacao (1970, 197001).

IMPORTANTE: rode no mesmo dia do load (logo apos E->T->L), pois list_file_today depende da data de modificacao dos arquivos.

Uso:
  py -m bots.mar_reposicao.validador
  py -m bots.mar_reposicao.validador 2026-03-10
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
TABELA = "rawdata.extranet_mar_reposicao"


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


def _read_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path, sep=";", encoding="utf-8", dtype=str, keep_default_na=False)


def _norm_key_pdv_sku(row: pd.Series) -> str:
    pdv = str(row.get("pdv", "") or "").strip()
    sku = str(row.get("sku", "") or "").strip()
    return f"{pdv}\0{sku}"


def _validar_arquivo(cur, path_csv: str, d: date) -> dict:
    nome = os.path.basename(path_csv)
    df = _read_csv(path_csv)

    if "sku" not in df.columns:
        return {"t": TABELA, "arq": nome, "ok": False, "erro": "coluna sku ausente no CSV"}
    if "arquivo_origem" not in df.columns:
        return {"t": TABELA, "arq": nome, "ok": False, "erro": "coluna arquivo_origem ausente no CSV"}

    mask = df["arquivo_origem"].astype(str).str.strip() == nome
    df_f = df.loc[mask].copy()
    n_csv = len(df_f)

    sku_s = df_f["sku"].astype(str).str.strip()
    vazios_sku_csv = int(((sku_s == "") | (sku_s.str.lower() == "nan")).sum())

    keys = df_f.apply(_norm_key_pdv_sku, axis=1)
    dup_csv = int(keys[sku_s != ""].duplicated().sum())

    cur.execute(
        f"""
        SELECT COUNT(*)::bigint AS n FROM {TABELA}
        WHERE arquivo_origem = %s
          AND (timezone('America/Sao_Paulo', dt_carga))::date = %s
        """,
        (nome, d),
    )
    n_db = int(cur.fetchone()["n"])

    cur.execute(
        f"""
        SELECT COUNT(*)::bigint AS n FROM {TABELA}
        WHERE arquivo_origem = %s
          AND (timezone('America/Sao_Paulo', dt_carga))::date = %s
          AND (sku IS NULL OR TRIM(sku::text) = '')
        """,
        (nome, d),
    )
    sku_vazio_db = int(cur.fetchone()["n"])

    cur.execute(
        f"""
        SELECT COUNT(*)::bigint AS n FROM (
            SELECT 1 FROM {TABELA}
            WHERE arquivo_origem = %s
              AND (timezone('America/Sao_Paulo', dt_carga))::date = %s
              AND sku IS NOT NULL AND TRIM(sku::text) <> ''
            GROUP BY COALESCE(NULLIF(TRIM(pdv::text), ''), ''), TRIM(sku::text)
            HAVING COUNT(*) > 1
        ) d
        """,
        (nome, d),
    )
    dup_grupos_db = int(cur.fetchone()["n"])

    cur.execute(
        f"""
        SELECT COUNT(*)::bigint AS n FROM {TABELA}
        WHERE arquivo_origem = %s
          AND (timezone('America/Sao_Paulo', dt_carga))::date = %s
          AND (
            data_lancamento LIKE '1970%%'
            OR TRIM(data_lancamento::text) = '197001'
            OR data_desativacao LIKE '1970%%'
            OR TRIM(data_desativacao::text) = '197001'
          )
        """,
        (nome, d),
    )
    n_datas_ruins = int(cur.fetchone()["n"])

    ok = (
        n_csv == n_db
        and vazios_sku_csv == 0
        and dup_csv == 0
        and sku_vazio_db == 0
        and dup_grupos_db == 0
        and n_datas_ruins == 0
    )

    return {
        "t": TABELA,
        "arq": nome,
        "ok": ok,
        "linhas_csv": n_csv,
        "linhas_db": n_db,
        "sku_vazio_csv": vazios_sku_csv,
        "dup_pdv_sku_csv": dup_csv,
        "sku_vazio_db": sku_vazio_db,
        "dup_pdv_sku_grupos_db": dup_grupos_db,
        "datas_corrompidas_db": n_datas_ruins,
    }


def run(d: date) -> bool:
    path = setup_download_paths(subdirname="mar_reposicao")
    dir_tratado = path["tratado"]
    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    ok_all = True
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        rows: list[dict] = []
        for p in list_file_today(dir_tratado):
            if not str(p).lower().endswith(".csv"):
                continue
            base = os.path.basename(p)
            if not base.lower().startswith("relatorio_reposicao"):
                continue
            rows.append(_validar_arquivo(cur, p, d))

        print(f"=== Validacao MAR Reposicao | dt_carga (America/Sao_Paulo) = {d} ===")
        if not rows:
            print("Nenhum relatorio_reposicao*.csv modificado hoje em tratado.")
            return True
        for row in rows:
            if "erro" in row:
                print(f"[FALHA] {row['t']} | {row['arq']} | erro={row['erro']}")
                ok_all = False
                continue
            tail = " ".join(f"{k}={v}" for k, v in row.items() if k not in ("t", "arq", "ok"))
            print(f"[{'OK' if row['ok'] else 'FALHA'}] {row['t']} | {row['arq']} | {tail}")
            if not row["ok"]:
                ok_all = False
        return ok_all
    finally:
        conn.close()


if __name__ == "__main__":
    dr = _parse_data_ref(sys.argv[1] if len(sys.argv) > 1 else None)
    sys.exit(0 if run(dr) else 1)
