import argparse
import os
import sys

import psycopg2

from utils.path import get_creds_from_json, setup_download_paths
from utils.logger import setup_logger

from bots.loja_digital.run_context import (
    add_loja_digital_date_args,
    list_tratado_csv_for_range,
    resolve_date_range_cli,
)

logger = setup_logger(__name__)

NOME_TABELA = "extranet_gi_loja_digital"


def load():
    parser = argparse.ArgumentParser(description="Carga loja_digital (CSV tratado -> banco)")
    add_loja_digital_date_args(parser)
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

    path = setup_download_paths(subdirname="extranet_loja_digital")

    files = list_tratado_csv_for_range(str(path["tratado"]), start_date_str, end_date_str)
    logger.info(
        "Intervalo %s a %s: %s arquivo(s) csv em %s",
        start_date_str,
        end_date_str,
        len(files),
        path["tratado"],
    )

    logger.info("===== INICIANDO CARREGAMENTO =====")
    for f in files:
        tamanho = os.path.getsize(f)
        logger.info("  - %s (%s bytes)", os.path.basename(f), tamanho)

    if len(files) == 0:
        logger.warning("NENHUM ARQUIVO ENCONTRADO PARA PROCESSAR!")
        cursor.close()
        conn.close()
        return

    from datetime import datetime

    dt_carga_agora = datetime.now()

    for file in files:
        nome_arquivo = os.path.basename(file)

        logger.info("\n>>> Processando arquivo: %s", nome_arquivo)

        nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")
        sql_delete = f"DELETE FROM {NOME_TABELA} WHERE arquivo_origem = %s"
        try:
            cursor.execute(sql_delete, (nome_arquivo_xlsx,))
            linhas_deletadas = cursor.rowcount
            logger.info("    Linhas deletadas: %s", linhas_deletadas)

            with open(file, "r", encoding="utf-8") as f:
                header = f.readline().strip()

            logger.info("    Header CSV: %s", header)
            colunas = header.replace(";", ",")
            logger.info("    Colunas para COPY: %s", colunas)

            copy_sql = f"""
                COPY {NOME_TABELA} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """

            logger.info("    Executando COPY...")
            with open(file, "r", encoding="utf-8") as f:
                primeira_linha = f.readline()
                segunda_linha = f.readline()
                f.seek(0)

                logger.info("    Primeira linha: %s", primeira_linha[:100])
                logger.info("    Segunda linha: %s", segunda_linha[:100])

                cursor.copy_expert(sql=copy_sql, file=f)

            sql_count = f"SELECT COUNT(*) FROM {NOME_TABELA} WHERE arquivo_origem = %s"
            cursor.execute(sql_count, (nome_arquivo_xlsx,))
            linhas_inseridas = cursor.fetchone()[0]
            logger.info("    ✅ Linhas inseridas com sucesso: %s", linhas_inseridas)

            sql_update = f"""
                UPDATE {NOME_TABELA}
                SET dt_carga = %s
                WHERE arquivo_origem = %s
                """
            cursor.execute(sql_update, (dt_carga_agora, nome_arquivo_xlsx))
            linhas_atualizadas = cursor.rowcount
            logger.info("    Linhas com dt_carga atualizada: %s", linhas_atualizadas)

        except psycopg2.errors.DataError as e:
            logger.error("    ❌ ERRO DE TIPO DE DADO: %s", str(e))
            logger.error("       Verifique se os tipos das colunas do CSV correspondem aos da tabela")
            conn.rollback()
            raise

        except Exception as e:
            logger.error("    ❌ Erro ao processar arquivo %s: %s", nome_arquivo, str(e))
            logger.error("       Tipo de erro: %s", type(e).__name__)
            conn.rollback()
            raise

    cursor.close()
    conn.close()
    logger.info("\n===== CARREGAMENTO FINALIZADO COM SUCESSO =====")


if __name__ == "__main__":
    load()
