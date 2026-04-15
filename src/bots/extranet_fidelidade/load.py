"""
Carregador de dados do Programa de Fidelidade para o banco de dados

Como usar:
    python -m bots.extranet_fidelidade.load
    python -m bots.extranet_fidelidade.load --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD
"""

import argparse
import os
import sys
from datetime import datetime

import psycopg2

from utils.path import get_creds_from_json, setup_download_paths
from utils.logger import setup_logger

from bots.extranet_fidelidade.run_context import (
    add_fidelidade_date_args,
    list_tratado_csv_for_range,
    resolve_date_range_cli,
)

logger = setup_logger(__name__)

NOME_TABELA_PDV = "extranet_gi_boletos_fidelidade"
NOME_TABELA_CONSULTOR = "extranet_gi_boletos_fidelidade_consultor"


def load():
    parser = argparse.ArgumentParser(
        description="Carga extranet_fidelidade (CSV tratado -> banco)",
    )
    add_fidelidade_date_args(parser)
    args = parser.parse_args()

    try:
        start_date_str, end_date_str = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    path = setup_download_paths(
        subdirname="extranet_fidelidade",
        extradirs=["tratado_consultor", "tratado_pdv"],
    )

    files_pdv = list_tratado_csv_for_range(str(path["tratado_pdv"]), start_date_str, end_date_str)
    files_consultor = list_tratado_csv_for_range(str(path["tratado_consultor"]), start_date_str, end_date_str)

    dt_carga_agora = datetime.now()

    logger.info("===== INICIANDO CARREGAMENTO =====")
    logger.info(
        "Intervalo %s a %s — PDV: %s arquivo(s), CONSULTOR: %s arquivo(s)",
        start_date_str,
        end_date_str,
        len(files_pdv),
        len(files_consultor),
    )

    logger.info("\n>>> Processando tabela: BOLETOS FIDELIDADE (PDV)")

    try:
        for file in files_pdv:
            nome_arquivo = os.path.basename(file)
            nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")

            logger.info("  Processando arquivo: %s", nome_arquivo)

            sql_delete = f"DELETE FROM {NOME_TABELA_PDV} WHERE arquivo_origem = %s"
            cursor.execute(sql_delete, (nome_arquivo_xlsx,))
            logger.info("    Linhas deletadas: %s", cursor.rowcount)

            with open(file, "r", encoding="utf-8") as f:
                header = f.readline().strip()
            colunas = header.replace(";", ",")

            copy_sql = f"""
                COPY {NOME_TABELA_PDV} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """

            with open(file, "r", encoding="utf-8") as f:
                cursor.copy_expert(sql=copy_sql, file=f)

            logger.info("    ✅ Dados inseridos com sucesso")

            sql_update = f"""
                UPDATE {NOME_TABELA_PDV}
                SET dt_carga = %s
                WHERE arquivo_origem = %s
                """
            cursor.execute(sql_update, (dt_carga_agora, nome_arquivo_xlsx))
            logger.info("    dt_carga atualizada: %s linhas", cursor.rowcount)

    except Exception as e:
        logger.error("❌ Erro ao processar PDV: %s", e)
        conn.rollback()
        raise

    logger.info("\n>>> Processando tabela: BOLETOS FIDELIDADE CONSULTOR")

    try:
        for file in files_consultor:
            nome_arquivo = os.path.basename(file)
            nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")

            logger.info("  Processando arquivo: %s", nome_arquivo)

            sql_delete = f"DELETE FROM {NOME_TABELA_CONSULTOR} WHERE arquivo_origem = %s"
            cursor.execute(sql_delete, (nome_arquivo_xlsx,))
            logger.info("    Linhas deletadas: %s", cursor.rowcount)

            with open(file, "r", encoding="utf-8") as f:
                header = f.readline().strip()
            colunas = header.replace(";", ",")

            copy_sql = f"""
                COPY {NOME_TABELA_CONSULTOR} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """

            with open(file, "r", encoding="utf-8") as f:
                cursor.copy_expert(sql=copy_sql, file=f)

            logger.info("    ✅ Dados inseridos com sucesso")

            sql_update = f"""
                UPDATE {NOME_TABELA_CONSULTOR}
                SET dt_carga = %s
                WHERE arquivo_origem = %s
                """
            cursor.execute(sql_update, (dt_carga_agora, nome_arquivo_xlsx))
            logger.info("    dt_carga atualizada: %s linhas", cursor.rowcount)

    except Exception as e:
        logger.error("❌ Erro ao processar CONSULTOR: %s", e)
        conn.rollback()
        raise

    cursor.close()
    conn.close()

    logger.info("\n===== CARREGAMENTO FINALIZADO COM SUCESSO =====")


if __name__ == "__main__":
    load()
