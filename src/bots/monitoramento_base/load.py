import argparse
import os

import psycopg2

from utils.path import get_creds_from_json, setup_download_paths
from utils.logger import setup_logger

from bots.monitoramento_base.run_context import (
    add_pipeline_date_args,
    resolve_ciclos_api,
    require_all_tratado_exist,
)

logger = setup_logger(__name__)


def load():
    parser = argparse.ArgumentParser(description="Carga monitoramento_base (tratado -> vd_monitoramento_por_pdv)")
    add_pipeline_date_args(parser)
    args = parser.parse_args()

    try:
        ciclos = resolve_ciclos_api(args)
    except ValueError as e:
        logger.error(str(e))
        raise SystemExit(1)

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    path = setup_download_paths(subdirname="monitoramento_base")

    try:
        files = require_all_tratado_exist(path["tratado"], ciclos)
    except FileNotFoundError as e:
        logger.error(str(e))
        cursor.close()
        conn.close()
        raise SystemExit(1)

    nome_tabela = "vd_monitoramento_por_pdv"

    for file in files:
        nome_arquivo = os.path.basename(file)

        sql_delete = f"delete from {nome_tabela} where arquivo_origem = %s"
        cursor.execute(sql_delete, (nome_arquivo,))

        with open(file, "r", encoding="utf-8") as f:
            header = f.readline().strip()

        colunas = header.replace(";", ",")

        copy_sql = f"""
            COPY {nome_tabela} ({colunas})
            FROM stdin WITH CSV HEADER DELIMITER as ';'
            """

        with open(file, "r", encoding="utf-8") as f:
            cursor.copy_expert(sql=copy_sql, file=f)

    cursor.close()
    conn.close()
    logger.info("Carga concluída (%s arquivo(s))", len(files))


if __name__ == "__main__":
    load()
