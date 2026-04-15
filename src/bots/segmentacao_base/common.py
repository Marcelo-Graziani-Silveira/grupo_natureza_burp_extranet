"""
Leitura e normalização da planilha segmentação base (compartilhado transform / validador).
"""
from __future__ import annotations

import os
from typing import Optional, Tuple

import pandas as pd
from unidecode import unidecode


def _tratamento(df: pd.DataFrame, file_basename_csv: str, colunas: list) -> pd.DataFrame:
    df = df.copy()
    df.columns = ["tier"] + colunas
    aux = file_basename_csv[20:].replace(".csv", "")
    ciclo = aux
    nome_arquivo = file_basename_csv
    df["base"] = 0
    df["ciclo"] = ciclo
    df["arquivo_origem"] = nome_arquivo
    return df


def read_xlsx_to_output_dataframe(path_xlsx: str) -> Optional[pd.DataFrame]:
    """
    Lê o xlsx como o transform e devolve o DataFrame que seria gravado no CSV.
    Retorna None se o arquivo não puder ser processado (mesma lógica do transform).
    """
    sheets = pd.ExcelFile(path_xlsx).sheet_names
    try:
        if len(sheets) > 1:
            df = pd.read_excel(path_xlsx, sheet_name=sheets[-1], skiprows=[0])
            colunas = list(map(str.lower, [x for x in df.columns.tolist() if "Unnamed" not in x]))
            colunas = list(map(unidecode, colunas))
            colunas = [x.replace(" ", "_") for x in colunas]

            n = df.shape[1]
            selected_columns = [0]
            for i in range(n):
                if i % 2 != 0:
                    selected_columns.append(i)

            df = pd.read_excel(path_xlsx, sheet_name=sheets[-1], skiprows=[0, 1])
            df = df.iloc[:, selected_columns]
        else:
            return None
    except Exception:
        return None

    nome = os.path.basename(path_xlsx).replace(".xlsx", ".csv")
    return _tratamento(df, nome, colunas)


def count_output_rows_from_xlsx(path_xlsx: str) -> Tuple[int, str]:
    """
    Retorna (n_linhas, nome_csv_arquivo_origem) para comparar com o banco.
    Levanta FileNotFoundError se o path não existir; ValueError se leitura falhar.
    """
    if not os.path.isfile(path_xlsx):
        raise FileNotFoundError(path_xlsx)
    df = read_xlsx_to_output_dataframe(path_xlsx)
    if df is None:
        raise ValueError(f"Não foi possível interpretar a planilha: {path_xlsx}")
    nome = os.path.basename(path_xlsx).replace(".xlsx", ".csv")
    return len(df), nome
