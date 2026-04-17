"""
Pos-load MFE Portfolio: CSV em tratado (list_file_today, mesmo criterio do load) vs rawdata.extranet_mfe_portfolio.

Regras por arquivo (arquivo_origem + dt_carga em America/Sao_Paulo):
- Contagem de linhas do CSV = COUNT(*) no banco para o mesmo arquivo_origem e data de carga.
- ciclo e codigo obrigatorios (NOT NULL no DDL) no CSV e no lote no banco.
- Nao ha checagem de duplicidade de chaves de negocio (a tabela admite varias linhas com mesmo ciclo/codigo/etc.).

IMPORTANTE: rode no mesmo dia do load (apos E->T->L), pois list_file_today depende da data de modificacao dos arquivos.

Uso:
  py -m bots.mfe_portfolio.validador
  py -m bots.mfe_portfolio.validador 2026-04-15
"""
from __future__ import annotations

import os
import sys
from datetime import date, datetime
from typing import Optional
from zoneinfo import ZoneInfo

import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor

from utils.file_interactions import list_file_today
from utils.path import get_creds_from_json, setup_download_paths

TZ = ZoneInfo("America/Sao_Paulo")
TABELA = "rawdata.extranet_mfe_portfolio"


def _parse_data_ref(arg: Optional[str]) -> date:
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


def _norm_ciclo_csv(val: str) -> str:
    s = str(val).strip()
    if s == "" or s.lower() == "nan":
        return ""
    try:
        return str(int(float(s)))
    except ValueError:
        return s


def _validar_arquivo(cur, path_csv: str, d: date) -> dict:
    nome = os.path.basename(path_csv)
    df = _read_csv(path_csv)

    if "ciclo" not in df.columns:
        return {"t": TABELA, "arq": nome, "ok": False, "erro": "coluna ciclo ausente no CSV"}
    if "codigo" not in df.columns:
        return {"t": TABELA, "arq": nome, "ok": False, "erro": "coluna codigo ausente no CSV"}
    if "arquivo_origem" not in df.columns:
        return {"t": TABELA, "arq": nome, "ok": False, "erro": "coluna arquivo_origem ausente no CSV"}

    mask = df["arquivo_origem"].astype(str).str.strip() == nome
    df_f = df.loc[mask].copy()
    n_csv = len(df_f)

    ciclos = df_f["ciclo"].map(_norm_ciclo_csv)
    codigos = df_f["codigo"].astype(str).str.strip()

    vazios_ciclo_csv = int((ciclos == "").sum())
    vazios_codigo_csv = int(
        ((codigos == "") | (codigos.str.lower() == "nan")).sum()
    )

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
          AND (ciclo IS NULL OR codigo IS NULL OR TRIM(codigo::text) = '')
        """,
        (nome, d),
    )
    null_obrigatorios_db = int(cur.fetchone()["n"])

    ok = (
        n_csv == n_db
        and vazios_ciclo_csv == 0
        and vazios_codigo_csv == 0
        and null_obrigatorios_db == 0
    )

    return {
        "t": TABELA,
        "arq": nome,
        "ok": ok,
        "linhas_csv": n_csv,
        "linhas_db": n_db,
        "ciclo_vazio_csv": vazios_ciclo_csv,
        "codigo_vazio_csv": vazios_codigo_csv,
        "ciclo_ou_codigo_null_db": null_obrigatorios_db,
    }


def run(d: date) -> bool:
    path = setup_download_paths(subdirname="mfe_portfolio")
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
            if not base.lower().startswith("mfe_portfolio"):
                continue
            rows.append(_validar_arquivo(cur, p, d))

        print(f"=== Validacao MFE Portfolio | dt_carga (America/Sao_Paulo) = {d} ===")
        if not rows:
            print("Nenhum mfe_portfolio*.csv modificado hoje em tratado.")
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
