"""
Validação loja_digital: planilhas em rawdata (extract) vs rawdata.extranet_gi_loja_digital.

Compara, por arquivo .xlsx:
  - quantidade de linhas na aba PDV (mesma leitura do transform)
  - soma da coluna CLIENTES ATENDIDOS

Intervalo de datas: igual ao extract — padrão d-3 a d-1; opcional --data-inicio / --data-fim.
"""

from __future__ import annotations

import argparse
import os
import sys
import warnings

import pandas as pd
import psycopg2

from utils.logger import setup_logger
from utils.path import get_creds_from_json, setup_download_paths

from bots.loja_digital.run_context import (
    add_loja_digital_date_args,
    list_rawdata_xlsx_for_range,
    resolve_date_range_cli,
)
from bots.loja_digital.pdv_sheet import resolve_pdv_sheet_name

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)

TABELA = "rawdata.extranet_gi_loja_digital"

_COL_CLIENTES = "CLIENTES ATENDIDOS"


def metricas_planilha(xlsx_path: str) -> tuple[int, int]:
    """Retorna (n_linhas, soma clientes_atendidos) na aba PDV."""
    nome_arq = os.path.basename(xlsx_path)
    sheet = resolve_pdv_sheet_name(xlsx_path)
    if sheet is None:
        xl = pd.ExcelFile(xlsx_path)
        logger.warning(
            "Sem aba PDV em %s (abas: %s). Downloads incompletos costumam trazer só FILTROS. "
            "Usando 0 linhas e soma 0 para confrontar com o banco.",
            nome_arq,
            list(xl.sheet_names),
        )
        return 0, 0

    df = pd.read_excel(xlsx_path, sheet_name=sheet, skiprows=[1])
    if _COL_CLIENTES not in df.columns:
        raise ValueError(f"Coluna '{_COL_CLIENTES}' ausente em {nome_arq} (aba {sheet!r})")
    n = len(df)
    soma = int(pd.to_numeric(df[_COL_CLIENTES], errors="coerce").fillna(0).sum())
    return n, soma


def metricas_banco(cursor, arquivo_xlsx: str) -> tuple[int, int]:
    cursor.execute(
        f"""
        SELECT
            COUNT(*)::bigint,
            COALESCE(SUM(clientes_atendidos), 0)::bigint
        FROM {TABELA}
        WHERE arquivo_origem = %s
        """,
        (arquivo_xlsx,),
    )
    row = cursor.fetchone()
    return int(row[0]), int(row[1])


def validar():
    parser = argparse.ArgumentParser(
        description="Validação loja_digital: linhas e soma clientes_atendidos (planilha vs banco)",
    )
    add_loja_digital_date_args(parser)
    args = parser.parse_args()

    try:
        start_date_str, end_date_str = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    path = setup_download_paths(subdirname="extranet_loja_digital")
    xlsx_paths = list_rawdata_xlsx_for_range(str(path["rawdata"]), start_date_str, end_date_str)

    logger.info(
        "Validando intervalo %s a %s — %s planilha(s) em rawdata",
        start_date_str,
        end_date_str,
        len(xlsx_paths),
    )

    if not xlsx_paths:
        logger.error("Nenhuma planilha lj_digital_* no intervalo.")
        sys.exit(1)

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    cursor = conn.cursor()

    failed = False
    try:
        for xlsx_path in xlsx_paths:
            nome = os.path.basename(xlsx_path)
            try:
                n_xlsx, sum_xlsx = metricas_planilha(xlsx_path)
            except Exception as e:
                logger.error("Erro ao ler %s: %s", nome, e)
                failed = True
                continue

            n_db, sum_db = metricas_banco(cursor, nome)

            ok_linhas = n_xlsx == n_db
            ok_soma = sum_xlsx == sum_db

            if ok_linhas and ok_soma:
                logger.info(
                    "OK %s — linhas=%s soma clientes_atendidos=%s (planilha e banco).",
                    nome,
                    n_xlsx,
                    sum_xlsx,
                )
            else:
                failed = True
                logger.error(
                    "Falha %s — linhas planilha=%s banco=%s | soma clientes_atendidos planilha=%s banco=%s",
                    nome,
                    n_xlsx,
                    n_db,
                    sum_xlsx,
                    sum_db,
                )
    finally:
        cursor.close()
        conn.close()

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    validar()
