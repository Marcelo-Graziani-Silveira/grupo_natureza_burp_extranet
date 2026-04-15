"""
Valida consistência entre planilhas em rawdata e a tabela vd_monitoramento_por_pdv.

Compara, por arquivo (vd_monitoramento_pdv_MM-AAAA.xlsx):
  - quantidade de linhas (exceto linha TOTAL) vs COUNT(*) no banco para arquivo_origem
  - soma da coluna BASE TOTAL (planilha) vs SUM(base_total) no banco

Datas: mesma regra do extract (padrão d-1; --dia; --ciclo; --data-inicio/--data-fim).
"""
from __future__ import annotations

import argparse
import os
import sys
import warnings

import openpyxl.worksheet._reader
import pandas as pd
import psycopg2

from utils.path import get_creds_from_json, setup_download_paths
from utils.logger import setup_logger

from bots.monitoramento_base.run_context import (
    add_pipeline_date_args,
    resolve_ciclos_api,
    require_all_rawdata_exist,
)

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)


def patched_cast_number(value):
    try:
        if value in ("Infinity", "+Infinity", "-Infinity", "inf", "-inf", "#DIV/0!"):
            return 0
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return 0


openpyxl.worksheet._reader._cast_number = patched_cast_number

COLUNAS = [
    "codigo_pdv",
    "base_total",
    "base_ativa",
    "ativos_base_total",
    "base_multimarca",
    "reais_por_ativo",
    "inativos_i1_i3",
    "inativos_i4_i6",
    "percentual_atividade_total",
    "percentual_churn",
    "inicios",
    "reinicios",
    "i6_recuperados",
    "perda_base",
]


def metricas_planilha(path_xlsx: str) -> tuple[int, int]:
    df = pd.read_excel(
        path_xlsx,
        sheet_name="MONITORAMENTO POR PDV",
        engine="openpyxl",
        engine_kwargs={"read_only": False},
    )
    if len(df.columns) < len(COLUNAS):
        raise ValueError(f"Colunas insuficientes: esperado {len(COLUNAS)}, obtido {len(df.columns)}")
    df.columns = COLUNAS
    mask_total = df["codigo_pdv"].astype(str).str.strip().str.upper() == "TOTAL"
    df = df.loc[~mask_total].copy()
    df["base_total"] = pd.to_numeric(df["base_total"], errors="coerce").fillna(0).astype("int64")
    linhas = len(df)
    soma = int(df["base_total"].sum())
    return linhas, soma


def metricas_banco(cursor, nome_csv: str) -> tuple[int, int]:
    cursor.execute(
        """
        SELECT COUNT(*)::bigint, COALESCE(SUM(base_total), 0)::bigint
        FROM vd_monitoramento_por_pdv
        WHERE arquivo_origem = %s
        """,
        (nome_csv,),
    )
    row = cursor.fetchone()
    return int(row[0]), int(row[1])


def validar():
    parser = argparse.ArgumentParser(description="Validação rawdata vs vd_monitoramento_por_pdv")
    add_pipeline_date_args(parser)
    args = parser.parse_args()

    try:
        ciclos = resolve_ciclos_api(args)
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)

    path = setup_download_paths(subdirname="monitoramento_base")
    rawdata = path["rawdata"]

    try:
        arquivos = require_all_rawdata_exist(rawdata, ciclos)
    except FileNotFoundError as e:
        logger.error(str(e))
        sys.exit(1)

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    cursor = conn.cursor()

    erros = []
    for xlsx in arquivos:
        base = os.path.basename(xlsx)
        nome_csv = base.replace(".xlsx", ".csv")

        try:
            n_file, sum_file = metricas_planilha(xlsx)
        except Exception as e:
            erros.append(f"{base}: falha ao ler planilha — {e}")
            continue

        n_db, sum_db = metricas_banco(cursor, nome_csv)

        if n_file != n_db or sum_file != sum_db:
            erros.append(
                f"{nome_csv}: linhas arquivo={n_file} banco={n_db}; "
                f"soma base_total arquivo={sum_file} banco={sum_db}"
            )
        else:
            logger.info("OK %s — linhas=%s soma_base_total=%s", nome_csv, n_file, sum_file)

    cursor.close()
    conn.close()

    if erros:
        logger.error("Validação falhou:\n%s", "\n".join(erros))
        sys.exit(1)
    logger.info("Validação concluída sem divergências (%s arquivo(s)).", len(arquivos))


if __name__ == "__main__":
    validar()
