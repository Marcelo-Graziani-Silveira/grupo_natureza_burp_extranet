"""
Valida contagem de linhas: planilha rawdata (mesma lógica do transform)
vs tabela vd_segmentacao_base (por arquivo_origem .csv).

Datas: mesma regra do extract (padrão d-1; --dia; --ciclo; --data-inicio/--data-fim).
"""
from __future__ import annotations

import argparse
import sys
import warnings

import psycopg2

from utils.logger import setup_logger
from utils.path import get_creds_from_json, setup_download_paths

from bots.segmentacao_base.common import count_output_rows_from_xlsx
from bots.segmentacao_base.run_context import (
    add_segmentacao_args,
    expected_rawdata_paths,
    resolve_ciclos_api_list,
)

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)

TABELA = "vd_segmentacao_base"


def contagem_banco(cursor, nome_csv: str) -> int:
    cursor.execute(
        f"SELECT COUNT(*)::bigint FROM {TABELA} WHERE arquivo_origem = %s",
        (nome_csv,),
    )
    return int(cursor.fetchone()[0])


def validar():
    parser = argparse.ArgumentParser(description="Validação segmentacao_base: planilha vs banco")
    add_segmentacao_args(parser)
    args = parser.parse_args()

    try:
        ciclos = resolve_ciclos_api_list(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    path = setup_download_paths(subdirname="segmentacao_base")
    xlsx_paths = expected_rawdata_paths(path["rawdata"], ciclos)

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    cursor = conn.cursor()

    failed = False
    try:
        for xlsx_path in xlsx_paths:
            try:
                n_arquivo, nome_csv = count_output_rows_from_xlsx(str(xlsx_path))
            except FileNotFoundError:
                logger.error("Arquivo ausente: %s", xlsx_path)
                failed = True
                continue
            except ValueError as e:
                logger.error("%s", e)
                failed = True
                continue

            n_db = contagem_banco(cursor, nome_csv)
            if n_arquivo != n_db:
                logger.error(
                    "Validação falhou: %s — linhas planilha=%s registros banco=%s",
                    nome_csv,
                    n_arquivo,
                    n_db,
                )
                failed = True
            else:
                logger.info("OK %s — linhas=%s (planilha e banco).", nome_csv, n_arquivo)
    finally:
        cursor.close()
        conn.close()

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    validar()
