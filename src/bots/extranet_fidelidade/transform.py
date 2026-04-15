"""
Transformador de dados do Programa de Fidelidade da Extranet

Este script realiza a transformação de dados de fidelidade extraídos da extranet.
Os dados são processados em duas abas: CONSULTOR e PDV, gerando CSVs separados.

Como usar:
    python -m bots.extranet_fidelidade.transform
    python -m bots.extranet_fidelidade.transform --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD
"""

import argparse
import os
import re
import sys
import warnings
from datetime import datetime

import pandas as pd

from utils.path import setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
from utils.logger import setup_logger

from bots.extranet_fidelidade.run_context import (
    add_fidelidade_date_args,
    list_rawdata_xlsx_for_range,
    resolve_date_range_cli,
)

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)


def extranet_fidelidade_transform():
    parser = argparse.ArgumentParser(
        description="Transformação extranet_fidelidade (rawdata -> tratado_consultor / tratado_pdv)",
    )
    add_fidelidade_date_args(parser)
    args = parser.parse_args()

    try:
        start_date_str, end_date_str = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    logger.info(
        "Iniciando transformação: extranet_fidelidade (%s a %s)",
        start_date_str,
        end_date_str,
    )

    path = setup_download_paths(
        subdirname="extranet_fidelidade",
        extradirs=["tratado_consultor", "tratado_pdv"],
    )

    todos_arquivos = list_rawdata_xlsx_for_range(str(path["rawdata"]), start_date_str, end_date_str)

    if not todos_arquivos:
        logger.warning("Nenhum arquivo xlsx no intervalo em %s", path["rawdata"])
        return

    logger.info("Encontrados %s arquivos para processar", len(todos_arquivos))

    dicionario_dtype_pdv = {
        "data": "timestamp",
        "pdv": "str",
        "boletos_fidelidade_resgate": "int64",
        "boletos_fidelidade": "int64",
        "arquivo_origem": "str",
        "dt_carga": "timestamp",
    }

    mapeamento_pdv = {
        "Unnamed: 0_level_0_CP/PDV/CONSULTOR": "pdv",
        "QTD. DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL": "boletos_fidelidade_resgate",
        "QTD. DE BOLETO FIDELIDADE_PERÍODO ATUAL": "boletos_fidelidade",
    }

    dicionario_dtype_consultor = {
        "data": "timestamp",
        "consultor": "str",
        "boletos_fidelidade_resgate": "int64",
        "boletos_fidelidade": "int64",
        "arquivo_origem": "str",
        "dt_carga": "timestamp",
    }

    mapeamento_consultor = {
        "Unnamed: 0_level_0_CP/PDV/CONSULTOR": "consultor",
        "QTD. DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL": "boletos_fidelidade_resgate",
        "QTD. DE BOLETO FIDELIDADE_PERÍODO ATUAL": "boletos_fidelidade",
        "QTD DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL": "boletos_fidelidade_resgate",
        "QTD DE BOLETO FIDELIDADE_PERÍODO ATUAL": "boletos_fidelidade",
        "EVOLUÇÃO % BOLETO COM RESGATE_Unnamed: 0_level_1": "consultor",
    }

    for file in todos_arquivos:
        try:
            logger.info("Processando arquivo: %s", os.path.basename(file))

            nome = os.path.basename(file)

            df_filtros = pd.read_excel(file, sheet_name="FILTROS")
            match = re.search(r"\d{2}/\d{2}/\d{4}", df_filtros["SELEÇÃO"][1])

            if not match:
                logger.warning("Data não encontrada nos filtros do arquivo: %s", file)
                continue

            primeira_data = match.group(0)
            data_formatada = datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
            dt_carga = datetime.now()

            try:
                logger.info("  Processando aba CONSULTOR")
                df = pd.read_excel(file, sheet_name="CONSULTOR", skiprows=[2], header=[0, 1])
                df.columns = ["_".join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
                df = df.rename(columns={k: v for k, v in mapeamento_consultor.items() if v is not None})

                df["data"] = data_formatada
                df["arquivo_origem"] = nome
                df["dt_carga"] = dt_carga

                colunas_existentes = [col for col in dicionario_dtype_consultor.keys() if col in df.columns]
                df = df[colunas_existentes]

                df_tratado = normalize_dataframe(df)
                df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype_consultor)

                csv_name = nome.replace(".xlsx", ".csv")
                caminho_saida = os.path.join(path["tratado_consultor"], csv_name)
                df_tratado.to_csv(caminho_saida, sep=";", index=False, encoding="utf-8")

                logger.info("    ✅ CONSULTOR processado com sucesso")

            except Exception as e:
                logger.error("    ❌ Erro ao processar aba CONSULTOR: %s", e)
                continue

            try:
                logger.info("  Processando aba PDV")
                df = pd.read_excel(file, sheet_name="PDV", skiprows=[2], header=[0, 1])
                df.columns = ["_".join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
                df = df.rename(columns={k: v for k, v in mapeamento_pdv.items() if v is not None})

                df["data"] = data_formatada
                df["arquivo_origem"] = nome
                df["dt_carga"] = dt_carga

                colunas_existentes = [col for col in dicionario_dtype_pdv.keys() if col in df.columns]
                df = df[colunas_existentes]

                df_tratado = normalize_dataframe(df)
                df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype_pdv)

                csv_name = nome.replace(".xlsx", ".csv")
                caminho_saida = os.path.join(path["tratado_pdv"], csv_name)
                df_tratado.to_csv(caminho_saida, sep=";", index=False, encoding="utf-8")

                logger.info("    ✅ PDV processado com sucesso")

            except Exception as e:
                logger.error("    ❌ Erro ao processar aba PDV: %s", e)
                continue

        except Exception as e:
            logger.error("Erro ao processar arquivo %s: %s", file, e)
            continue

    logger.info("Transformação concluída com sucesso")


if __name__ == "__main__":
    extranet_fidelidade_transform()
