"""
Validação extranet_fidelidade: planilha rawdata (aba PDV) vs rawdata.extranet_gi_boletos_fidelidade.

Por arquivo fidelidade_DD-MM-YYYY.xlsx:
  - quantidade de linhas (mesma leitura/transform da aba PDV)
  - soma da coluna boletos_fidelidade (após mapeamento)

Intervalo de datas: igual ao extract — padrão [d-3, d-1]; opcional --data-inicio / --data-fim.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import warnings
from datetime import datetime

import pandas as pd
import psycopg2

from utils.logger import setup_logger
from utils.path import get_creds_from_json, setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types

from bots.extranet_fidelidade.run_context import (
    add_fidelidade_date_args,
    list_rawdata_xlsx_for_range,
    resolve_date_range_cli,
)

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)

TABELA_PDV = "rawdata.extranet_gi_boletos_fidelidade"

MAPEAMENTO_PDV = {
    "Unnamed: 0_level_0_CP/PDV/CONSULTOR": "pdv",
    "QTD. DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL": "boletos_fidelidade_resgate",
    "QTD. DE BOLETO FIDELIDADE_PERÍODO ATUAL": "boletos_fidelidade",
}

DICIONARIO_DTYPE_PDV = {
    "data": "timestamp",
    "pdv": "str",
    "boletos_fidelidade_resgate": "int64",
    "boletos_fidelidade": "int64",
    "arquivo_origem": "str",
    "dt_carga": "timestamp",
}


def metricas_pdv_xlsx(xlsx_path: str) -> tuple[int, int]:
    """Mesma lógica da aba PDV em transform (inclui normalize + tipos)."""
    nome = os.path.basename(xlsx_path)

    df_filtros = pd.read_excel(xlsx_path, sheet_name="FILTROS")
    m = re.search(r"\d{2}/\d{2}/\d{4}", str(df_filtros["SELEÇÃO"][1]))
    if not m:
        raise ValueError("Data não encontrada nos filtros.")
    data_formatada = datetime.strptime(m.group(0), "%d/%m/%Y").strftime("%Y-%m-%d")
    dt_carga = datetime.now()

    df = pd.read_excel(xlsx_path, sheet_name="PDV", skiprows=[2], header=[0, 1])
    df.columns = ["_".join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
    df = df.rename(columns={k: v for k, v in MAPEAMENTO_PDV.items() if v is not None})
    df["data"] = data_formatada
    df["arquivo_origem"] = nome
    df["dt_carga"] = dt_carga

    colunas_existentes = [col for col in DICIONARIO_DTYPE_PDV.keys() if col in df.columns]
    df = df[colunas_existentes]

    df_tratado = normalize_dataframe(df)
    df_tratado = convert_dataframe_types(df_tratado, DICIONARIO_DTYPE_PDV)

    n = len(df_tratado)
    soma = int(df_tratado["boletos_fidelidade"].sum())
    return n, soma


def metricas_banco(cursor, arquivo_xlsx: str) -> tuple[int, int]:
    cursor.execute(
        f"""
        SELECT
            COUNT(*)::bigint,
            COALESCE(SUM(boletos_fidelidade), 0)::bigint
        FROM {TABELA_PDV}
        WHERE arquivo_origem = %s
        """,
        (arquivo_xlsx,),
    )
    row = cursor.fetchone()
    return int(row[0]), int(row[1])


def validar():
    parser = argparse.ArgumentParser(
        description="Validação PDV: linhas e soma boletos_fidelidade (planilha vs banco)",
    )
    add_fidelidade_date_args(parser)
    args = parser.parse_args()

    try:
        start_date_str, end_date_str = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    path = setup_download_paths(subdirname="extranet_fidelidade")
    xlsx_paths = list_rawdata_xlsx_for_range(str(path["rawdata"]), start_date_str, end_date_str)

    logger.info(
        "Validando %s a %s — %s planilha(s) em rawdata (PDV)",
        start_date_str,
        end_date_str,
        len(xlsx_paths),
    )

    if not xlsx_paths:
        logger.error("Nenhuma planilha fidelidade_* no intervalo.")
        sys.exit(1)

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    cursor = conn.cursor()

    failed = False
    try:
        for xlsx_path in xlsx_paths:
            nome = os.path.basename(xlsx_path)
            try:
                n_xlsx, sum_xlsx = metricas_pdv_xlsx(xlsx_path)
            except Exception as e:
                logger.error("Erro ao ler %s: %s", nome, e)
                failed = True
                continue

            n_db, sum_db = metricas_banco(cursor, nome)

            if n_xlsx == n_db and sum_xlsx == sum_db:
                logger.info(
                    "OK %s — linhas=%s soma boletos_fidelidade=%s (planilha e banco).",
                    nome,
                    n_xlsx,
                    sum_xlsx,
                )
            else:
                failed = True
                logger.error(
                    "Falha %s — linhas planilha=%s banco=%s | soma boletos_fidelidade planilha=%s banco=%s",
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
