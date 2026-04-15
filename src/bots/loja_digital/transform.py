"""
Transformador de dados da Extranet Loja Digital

Este script realiza a transformação de dados de performance da loja digital extraídos da extranet.
Os dados são processados para ambas as origens (ACTIVE e RECEPTIVE) e salvos em formato CSV.

Como usar:
    python -m bots.loja_digital.transform
    python -m bots.loja_digital.transform --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD
"""

import argparse
import os
import sys
import warnings
from datetime import datetime

import pandas as pd

from utils.path import setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
from utils.logger import setup_logger

from bots.loja_digital.run_context import (
    add_loja_digital_date_args,
    list_rawdata_xlsx_for_range,
    resolve_date_range_cli,
)
from bots.loja_digital.pdv_sheet import (
    data_filtros_ou_nome_arquivo,
    resolve_pdv_sheet_name,
)

warnings.filterwarnings("ignore")


def extranet_loja_digital_transform():
    logger = setup_logger("loja_digital_transform")

    parser = argparse.ArgumentParser(
        description="Transformação loja_digital (rawdata xlsx -> tratado csv)",
    )
    add_loja_digital_date_args(parser)
    args = parser.parse_args()

    try:
        start_date_str, end_date_str = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    try:
        logger.info("Iniciando transformação de dados: loja_digital (%s a %s)", start_date_str, end_date_str)

        path = setup_download_paths(subdirname="extranet_loja_digital")

        todos_arquivos = list_rawdata_xlsx_for_range(str(path["rawdata"]), start_date_str, end_date_str)

        arquivo_xlsx_active = [f for f in todos_arquivos if "active" in f.lower()]
        arquivo_xlsx_receptive = [f for f in todos_arquivos if "receptive" in f.lower()]

        if not arquivo_xlsx_active and not arquivo_xlsx_receptive:
            logger.warning("Nenhum arquivo xlsx no intervalo para processar em %s", path["rawdata"])
            return

        logger.info(
            "Encontrados %s arquivos ACTIVE e %s arquivos RECEPTIVE",
            len(arquivo_xlsx_active),
            len(arquivo_xlsx_receptive),
        )

        dicionario_dtype = {
            "data": "timestamp",
            "origem": "str",
            "cod_pdv": "str",
            "clientes_encaminhados": "int64",
            "clientes_atendidos": "int64",
            "tme_ajustado": "str",
            "clientes_convertidos": "int64",
            "percentual_conversao": "float64",
            "receita_reais": "float64",
            "boleto_medio_reais": "float64",
            "arquivo_origem": "str",
            "dt_carga": "timestamp",
        }

        mapeamento = {
            "PDV": "cod_pdv",
            "CLIENTES ENCAMINHADOS": "clientes_encaminhados",
            "CLIENTES ATENDIDOS": "clientes_atendidos",
            "TME AJUSTADO": "tme_ajustado",
            "CLIENTES CONVERTIDOS": "clientes_convertidos",
            "% CONVERSÃO": "percentual_conversao",
            "RECEITA (R$)": "receita_reais",
            "BOLETO MEDIO (R$)": "boleto_medio_reais",
        }

        def processar_arquivos(files: list, origem_label: str):
            for file in files:
                try:
                    nome = os.path.basename(file)
                    logger.info("Processando arquivo %s: %s", origem_label, nome)

                    data_formatada = data_filtros_ou_nome_arquivo(file, nome)
                    if not data_formatada:
                        logger.warning("Data não encontrada (FILTROS/nome) para: %s", file)
                        continue

                    sheet = resolve_pdv_sheet_name(file)
                    if sheet is None:
                        logger.warning(
                            "Sem aba PDV em %s; gerando CSV vazio (0 linhas) para o load "
                            "executar DELETE e manter active/receptive alinhados.",
                            nome,
                        )
                        df_vazio = pd.DataFrame(columns=list(dicionario_dtype.keys()))
                        df_tratado = normalize_dataframe(df_vazio)
                        df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype)
                        out_name = nome.replace(".xlsx", ".csv")
                        df_tratado.to_csv(
                            os.path.join(path["tratado"], out_name),
                            sep=";",
                            index=False,
                            encoding="utf-8",
                        )
                        logger.info("CSV vazio gerado: %s", out_name)
                        continue

                    df = pd.read_excel(file, sheet_name=sheet, skiprows=[1])

                    df = df.rename(columns={k: v for k, v in mapeamento.items() if k in df.columns})
                    df["data"] = data_formatada
                    df["arquivo_origem"] = nome
                    df["dt_carga"] = datetime.now()
                    df["origem"] = origem_label

                    colunas_existentes = [col for col in dicionario_dtype.keys() if col in df.columns]
                    df = df[colunas_existentes]

                    df_tratado = normalize_dataframe(df)
                    df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype)
                    out_name = nome.replace(".xlsx", ".csv")
                    df_tratado.to_csv(
                        os.path.join(path["tratado"], out_name),
                        sep=";",
                        index=False,
                        encoding="utf-8",
                    )

                    logger.info("Arquivo processado com sucesso: %s", nome)

                except Exception as e:
                    logger.error("Erro ao processar arquivo %s: %s", file, str(e))
                    continue

        processar_arquivos(arquivo_xlsx_active, "ativo")
        processar_arquivos(arquivo_xlsx_receptive, "receptivo")

        logger.info("Transformação concluída com sucesso")

    except Exception as e:
        logger.error("Erro geral na transformação: %s", str(e))
        raise


def transform():
    """Alias para compatibilidade com padrão ETL"""
    return extranet_loja_digital_transform()


if __name__ == "__main__":
    transform()
