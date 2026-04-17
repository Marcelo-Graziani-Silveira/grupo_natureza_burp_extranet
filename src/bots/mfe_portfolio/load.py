import argparse
import os
from typing import Optional

import psycopg2

from utils.file_interactions import list_file_today
from utils.path import get_creds_from_json, setup_download_paths

TABELA_QUALIFICADA = "rawdata.extranet_mfe_portfolio"


def load(ciclo_reprocessamento: Optional[int] = None):
    """
    Carga do CSV tratado em rawdata.extranet_mfe_portfolio.

    ciclo_reprocessamento:
        Se None (padrao / ETL diaria): DELETE apenas onde arquivo_origem = nome do CSV do dia.
        Se informado (reprocessamento): DELETE todas as linhas com esse ciclo no banco,
        depois COPY do arquivo (permite recarregar um ciclo sem depender só do arquivo_origem).
    """
    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    path = setup_download_paths(subdirname="mfe_portfolio")
    files = list_file_today(path["tratado"])

    if not files:
        print("Nenhum arquivo encontrado em tratado para carregar.")
        cursor.close()
        conn.close()
        return

    arquivo_path = files[0]
    base_name = os.path.basename(arquivo_path)

    if ciclo_reprocessamento is not None:
        cursor.execute(
            f"DELETE FROM {TABELA_QUALIFICADA} WHERE ciclo = %s",
            (ciclo_reprocessamento,),
        )
        print(
            f"Reprocessamento: removidas {cursor.rowcount} linha(s) com ciclo = {ciclo_reprocessamento}."
        )
    else:
        cursor.execute(
            f"DELETE FROM {TABELA_QUALIFICADA} WHERE arquivo_origem = %s",
            (base_name,),
        )
        print(
            f"Carga diaria: removidas {cursor.rowcount} linha(s) com arquivo_origem = {base_name!r}."
        )

    with open(arquivo_path, "r", encoding="utf-8") as f:
        header = f.readline().strip()

    lista_colunas = header.split(";")

    cols_sql = ", ".join(lista_colunas)
    copy_sql = f"""
        COPY {TABELA_QUALIFICADA} ({cols_sql})
        FROM stdin WITH CSV HEADER DELIMITER ';'
        """

    with open(arquivo_path, "r", encoding="utf-8") as f:
        cursor.copy_expert(sql=copy_sql, file=f)

    print(f"Carga concluida: {base_name}")

    cursor.close()
    conn.close()


def _parse_args():
    p = argparse.ArgumentParser(description="Carga MFE Portfolio no PostgreSQL.")
    p.add_argument(
        "--ciclo",
        type=int,
        default=None,
        metavar="N",
        help=(
            "Reprocessamento: apaga todas as linhas com este ciclo antes do COPY. "
            "Omitir = apagar apenas por arquivo_origem (fluxo diario)."
        ),
    )
    return p.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    load(ciclo_reprocessamento=args.ciclo)
