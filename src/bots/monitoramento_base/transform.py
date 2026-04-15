import argparse
import os
import warnings

import numpy as np
import openpyxl.worksheet._reader
import pandas as pd

from utils.path import setup_download_paths
from utils.logger import setup_logger

from bots.monitoramento_base.run_context import (
    add_pipeline_date_args,
    resolve_ciclos_api,
    require_all_rawdata_exist,
)

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)

# --- MONKEY PATCH (Correção da biblioteca em tempo de execução) ---
def patched_cast_number(value):
    try:
        if value in ("Infinity", "+Infinity", "-Infinity", "inf", "-inf", "#DIV/0!"):
            return 0
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return 0


openpyxl.worksheet._reader._cast_number = patched_cast_number


def tratamento(df, nome):
    df.columns = [
        "codigo_pdv",
        "base_total",
        "base_ativa",
        "ativos_base_total",
        "base_multimarca",
        "reais_por_ativo",
        "inativos_i1_i3",
        "inativos_i4_i6",
        "percentual_atividade_total",
        "percentual_churn",
        "inicios",
        "reinicios",
        "i6_recuperados",
        "perda_base",
    ]

    df.drop(df[df["codigo_pdv"] == "TOTAL"].index, inplace=True)

    df.fillna(0, inplace=True)
    df.replace([np.inf, -np.inf], 0, inplace=True)

    df["codigo_pdv"] = df["codigo_pdv"].astype(int)
    df["base_total"] = df["base_total"].astype(int)
    df["base_ativa"] = df["base_ativa"].astype(int)
    df["ativos_base_total"] = df["ativos_base_total"].astype(int)
    df["base_multimarca"] = df["base_multimarca"].astype(int)
    df["reais_por_ativo"] = df["reais_por_ativo"].astype(float)
    df["inativos_i1_i3"] = df["inativos_i1_i3"].astype(int)
    df["inativos_i4_i6"] = df["inativos_i4_i6"].astype(int)
    df["percentual_atividade_total"] = df["percentual_atividade_total"].astype(float)
    df["percentual_churn"] = df["percentual_churn"].astype(float)
    df["inicios"] = df["inicios"].astype(int)
    df["reinicios"] = df["reinicios"].astype(int)
    df["i6_recuperados"] = df["i6_recuperados"].astype(int)
    df["perda_base"] = df["perda_base"].astype(int)

    df["ciclo"] = nome.split("_")[-1].replace("-", "/").replace(".csv", "")
    df["arquivo_origem"] = nome

    return df


def transform():
    parser = argparse.ArgumentParser(description="Transformação monitoramento_base (rawdata -> tratado)")
    add_pipeline_date_args(parser)
    args = parser.parse_args()

    try:
        ciclos = resolve_ciclos_api(args)
    except ValueError as e:
        logger.error(str(e))
        raise SystemExit(1)

    path = setup_download_paths(subdirname="monitoramento_base")
    rawdata = path["rawdata"]
    tratado = path["tratado"]

    try:
        files = require_all_rawdata_exist(rawdata, ciclos)
    except FileNotFoundError as e:
        logger.error(str(e))
        raise SystemExit(1)

    for file in files:
        logger.info("Processando %s", file)
        df = pd.read_excel(
            file,
            sheet_name="MONITORAMENTO POR PDV",
            engine="openpyxl",
            engine_kwargs={"read_only": False},
        )

        nome = os.path.basename(file).replace(".xlsx", ".csv")
        df = tratamento(df, nome)
        df.to_csv(os.path.join(tratado, nome), sep=";", encoding="utf-8", index=False)

    logger.info("Transformação concluída (%s arquivo(s))", len(files))


if __name__ == "__main__":
    transform()
