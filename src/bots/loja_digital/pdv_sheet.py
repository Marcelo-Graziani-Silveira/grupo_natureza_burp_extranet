"""Resolução da aba PDV e da data de referência nas planilhas Loja Digital."""

from __future__ import annotations

import re
from datetime import datetime

import pandas as pd


def resolve_pdv_sheet_name(xlsx_path: str) -> str | None:
    """Nome da aba PDV (variações de capitalização) ou None se não existir."""
    xl = pd.ExcelFile(xlsx_path)
    for name in xl.sheet_names:
        if name.strip().upper() == "PDV":
            return name
    for name in xl.sheet_names:
        compact = name.replace(" ", "").upper()
        if "PDV" in compact and "FILTRO" not in compact:
            return name
    return None


def data_referencia_do_nome_arquivo(nome_arquivo: str) -> str | None:
    """lj_digital_*_DD-MM-YYYY.xlsx -> YYYY-MM-DD."""
    m = re.search(r"_(\d{2}-\d{2}-\d{4})\.xlsx$", nome_arquivo, re.I)
    if not m:
        return None
    return datetime.strptime(m.group(1), "%d-%m-%Y").strftime("%Y-%m-%d")


def data_filtros_ou_nome_arquivo(file_path: str, nome_arquivo: str) -> str | None:
    """Data a partir da aba FILTROS; se falhar, usa a data do nome do arquivo."""
    try:
        df_filtros = pd.read_excel(file_path, sheet_name="FILTROS")
        match = re.search(r"\d{2}/\d{2}/\d{4}", str(df_filtros["SELEÇÃO"][1]))
        if match:
            return datetime.strptime(match.group(0), "%d/%m/%Y").strftime("%Y-%m-%d")
    except Exception:
        pass
    return data_referencia_do_nome_arquivo(nome_arquivo)
