import argparse
import os
import warnings

import psycopg2

from utils.path import get_creds_from_json, setup_download_paths
from utils.logger import setup_logger

from bots.omni_quality.run_context import add_omni_date_args, resolve_date_range, require_tratado_file

warnings.filterwarnings("ignore")

TABELA = "rawdata.extranet_gi_detalhe_pedidos_omni"
STAGING = "_omni_staging"
PK_COLS = ("pdv", "cod_pedido")


def _sql_upsert_from_staging(colunas_csv: str) -> str:
    cols = [c.strip() for c in colunas_csv.split(",") if c.strip()]
    pk_lower = {c.lower() for c in PK_COLS}
    update_cols = [c for c in cols if c.lower() not in pk_lower]
    if not update_cols:
        raise ValueError("Nenhuma coluna para atualizar além da chave (pdv, cod_pedido).")
    set_clause = ", ".join(f"{c} = EXCLUDED.{c}" for c in update_cols)
    return f"""
        INSERT INTO {TABELA}
        SELECT * FROM {STAGING}
        ON CONFLICT ({", ".join(PK_COLS)}) DO UPDATE SET {set_clause}
        """


def extranet_omni_load():
    logger = setup_logger("omni_quality_load")

    parser = argparse.ArgumentParser(description="Carga omni_quality (tratado -> banco)")
    add_omni_date_args(parser)
    args = parser.parse_args()

    try:
        _, end_date_str = resolve_date_range(args)
    except ValueError as e:
        logger.error(str(e))
        raise SystemExit(1)

    try:
        logger.info("Conectando ao banco de dados...")
        params = get_creds_from_json(credfile="connectioneverest.json")
        conn = psycopg2.connect(**params)
        conn.autocommit = True
        cursor = conn.cursor()
        logger.info("Conexão estabelecida com sucesso")

        path = setup_download_paths(subdirname="omni_quality")

        try:
            file = require_tratado_file(path["tratado"], end_date_str)
        except FileNotFoundError as e:
            logger.error(str(e))
            cursor.close()
            conn.close()
            raise SystemExit(1)

        nome_arquivo = os.path.basename(file)
        nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")

        logger.info("Processando arquivo: %s", nome_arquivo)

        with open(file, "r", encoding="utf-8") as f:
            header = f.readline().strip()

        colunas = header.replace(";", ",")

        cursor.execute(f"DROP TABLE IF EXISTS {STAGING}")
        cursor.execute(f"CREATE TEMP TABLE {STAGING} (LIKE {TABELA} INCLUDING DEFAULTS)")

        copy_sql = f"""
            COPY {STAGING} ({colunas})
            FROM stdin WITH CSV HEADER DELIMITER as ';'
            """

        with open(file, "r", encoding="utf-8") as f:
            cursor.copy_expert(sql=copy_sql, file=f)

        sql_delete = f"DELETE FROM {TABELA} WHERE arquivo_origem = %s"
        cursor.execute(sql_delete, (nome_arquivo_xlsx,))
        logger.info("Removidos %s registros existentes para %s", cursor.rowcount, nome_arquivo_xlsx)

        upsert_sql = _sql_upsert_from_staging(colunas)
        cursor.execute(upsert_sql)
        logger.info("Upsert concluído (%s linhas inseridas/atualizadas).", cursor.rowcount)

        cursor.execute(f"SELECT COUNT(*) FROM {TABELA} WHERE arquivo_origem = %s", (nome_arquivo_xlsx,))
        inserted_rows = cursor.fetchone()[0]
        logger.info("Registros na tabela para %s: %s", nome_arquivo_xlsx, inserted_rows)

        logger.info("Carregamento concluído com sucesso")

    except Exception as e:
        logger.error(f"Erro geral no carregamento: {str(e)}")
        raise
    finally:
        try:
            if "cursor" in locals():
                cursor.close()
            if "conn" in locals():
                conn.close()
            logger.info("Conexão com banco fechada")
        except Exception:
            pass


def load():
    return extranet_omni_load()


if __name__ == "__main__":
    load()
