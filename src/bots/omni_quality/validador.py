"""
Valida contagem de linhas: planilha rawdata (aba DETALHAMENTO DOS PEDIDOS)
vs tabela rawdata.extranet_gi_detalhe_pedidos_omni (por arquivo_origem .xlsx).

Datas: mesma regra do extract (padrão: 1º do mês até d-1; ou --data-inicio/--data-fim).
"""
from __future__ import annotations

import argparse
import sys
import warnings

import pandas as pd
import psycopg2

from utils.path import get_creds_from_json, setup_download_paths
from utils.logger import setup_logger

from bots.omni_quality.run_context import (
    add_omni_date_args,
    resolve_date_range,
    require_rawdata_file,
    filename_for_range,
)

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)

TABELA = "rawdata.extranet_gi_detalhe_pedidos_omni"


def contagem_planilha(path_xlsx: str) -> int:
    df = pd.read_excel(path_xlsx, sheet_name="DETALHAMENTO DOS PEDIDOS", header=[1])
    return len(df)


def contagem_banco(cursor, nome_xlsx: str) -> int:
    cursor.execute(
        f"SELECT COUNT(*)::bigint FROM {TABELA} WHERE arquivo_origem = %s",
        (nome_xlsx,),
    )
    return int(cursor.fetchone()[0])


def validar():
    parser = argparse.ArgumentParser(description="Validação omni_quality: rawdata vs banco")
    add_omni_date_args(parser)
    args = parser.parse_args()

    try:
        _, end_date_str = resolve_date_range(args)
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)

    path = setup_download_paths(subdirname="omni_quality")
    try:
        xlsx_path = require_rawdata_file(path["rawdata"], end_date_str)
    except FileNotFoundError as e:
        logger.error(str(e))
        sys.exit(1)

    nome_xlsx = filename_for_range(end_date_str)

    try:
        n_arquivo = contagem_planilha(xlsx_path)
    except Exception as e:
        logger.error("Falha ao ler planilha: %s", e)
        sys.exit(1)

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    cursor = conn.cursor()
    n_db = contagem_banco(cursor, nome_xlsx)
    cursor.close()
    conn.close()

    if n_arquivo != n_db:
        logger.error(
            "Validação falhou: %s — linhas planilha=%s registros banco=%s",
            nome_xlsx,
            n_arquivo,
            n_db,
        )
        sys.exit(1)

    logger.info("OK %s — linhas=%s (planilha e banco).", nome_xlsx, n_arquivo)


if __name__ == "__main__":
    validar()
