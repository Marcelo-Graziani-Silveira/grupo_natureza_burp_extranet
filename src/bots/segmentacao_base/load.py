import argparse
import os
import sys

import psycopg2

from utils.logger import setup_logger
from utils.path import get_creds_from_json, setup_download_paths

from bots.segmentacao_base.run_context import add_segmentacao_args, expected_tratado_paths, resolve_ciclos_api_list

logger = setup_logger("segmentacao_base_load")

NOME_TABELA = "vd_segmentacao_base"


def load():
    parser = argparse.ArgumentParser(description="Carga segmentacao_base (tratado -> banco)")
    add_segmentacao_args(parser)
    args = parser.parse_args()

    try:
        ciclos = resolve_ciclos_api_list(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    path = setup_download_paths(subdirname="segmentacao_base")
    csv_paths = expected_tratado_paths(path["tratado"], ciclos)

    try:
        for csv_path in csv_paths:
            if not os.path.isfile(csv_path):
                logger.error("Arquivo tratado ausente: %s", csv_path)
                sys.exit(1)

            nome_arquivo = os.path.basename(csv_path)

            cursor.execute(
                f"DELETE FROM {NOME_TABELA} WHERE arquivo_origem = %s",
                (nome_arquivo,),
            )
            logger.info("Removidos %s registros para arquivo_origem=%s", cursor.rowcount, nome_arquivo)

            with open(csv_path, "r", encoding="utf-8") as f:
                header = f.readline().strip()

            colunas = header.replace(";", ",")

            copy_sql = f"""
                COPY {NOME_TABELA} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """

            with open(csv_path, "r", encoding="utf-8") as f:
                cursor.copy_expert(sql=copy_sql, file=f)

            logger.info("Carga concluída: %s", nome_arquivo)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    load()
