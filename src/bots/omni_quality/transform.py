import argparse
import os
import warnings
from datetime import datetime

import pandas as pd

from utils.path import setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
from utils.logger import setup_logger

from bots.omni_quality.run_context import add_omni_date_args, resolve_date_range, require_rawdata_file

warnings.filterwarnings("ignore")


def extranet_omni_transform():
    logger = setup_logger("omni_quality_transform")

    parser = argparse.ArgumentParser(description="Transformação omni_quality (rawdata -> tratado)")
    add_omni_date_args(parser)
    args = parser.parse_args()

    try:
        _, end_date_str = resolve_date_range(args)
    except ValueError as e:
        logger.error(str(e))
        raise SystemExit(1)

    path = setup_download_paths(subdirname="omni_quality")

    try:
        file = require_rawdata_file(path["rawdata"], end_date_str)
    except FileNotFoundError as e:
        logger.error(str(e))
        raise SystemExit(1)

    dicionario_dtype = {
        "pdv": "str",
        "cod_pedido": "str",
        "separado_prazo": "str",
        "data_aprovacao": "timestamp",
        "data_prometida_consumidor": "timestamp",
        "data_pronto_retirada": "timestamp",
        "tempo_medio_separacao": "str",
        "quebra_estoque": "str",
        "expirado_nao_retirado": "str",
        "arquivo_origem": "str",
        "dt_carga": "timestamp",
    }

    mapeamento = {
        "PDV": "pdv",
        "COD DO PEDIDO": "cod_pedido",
        "SEPARADO NO PRAZO?": "separado_prazo",
        "DATA DE APROVAÇÃO": "data_aprovacao",
        "DATA PROMETIDA AO CONSUMIDOR": "data_prometida_consumidor",
        "DATA PRONTO PARA RETIRADA": "data_pronto_retirada",
        "TEMPO MÉDIO DE SEPARAÇÃO": "tempo_medio_separacao",
        "QUEBRA DE ESTOQUE ": "quebra_estoque",
        "EXPIRADO NÃO RETIRADO": "expirado_nao_retirado",
    }

    try:
        logger.info("Processando arquivo: %s", os.path.basename(file))

        df = pd.read_excel(file, sheet_name="DETALHAMENTO DOS PEDIDOS", header=[1])

        nome = os.path.basename(file)
        df = df.rename(columns={k: v for k, v in mapeamento.items() if k in df.columns})

        df["arquivo_origem"] = nome
        df["dt_carga"] = datetime.now()

        colunas_existentes = [col for col in dicionario_dtype.keys() if col in df.columns]
        df = df[colunas_existentes]

        df_tratado = normalize_dataframe(df)
        df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype)

        nome_saida = nome.replace(".xlsx", ".csv")
        caminho_saida = os.path.join(path["tratado"], nome_saida)
        df_tratado.to_csv(caminho_saida, sep=";", index=False, encoding="utf-8")

        logger.info("Arquivo processado com sucesso: %s", nome_saida)
    except Exception as e:
        logger.error("Erro ao processar arquivo %s: %s", file, str(e))
        raise

    logger.info("Processamento concluído com sucesso")


def transform():
    return extranet_omni_transform()


if __name__ == "__main__":
    transform()
