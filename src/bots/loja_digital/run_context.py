"""
Contexto compartilhado loja_digital: intervalo de datas alinhado ao extract.

Padrão (sem argumentos): data inicial = d-3, data final = d-1 (mesmo que extract).
"""
from __future__ import annotations

import argparse
import os
import re
from datetime import datetime, timedelta
from typing import List, Tuple

LJ_DIGITAL_XLSX_RE = re.compile(
    r"^lj_digital_(active|receptive)_(\d{2}-\d{2}-\d{4})\.xlsx$", re.I
)
LJ_DIGITAL_CSV_RE = re.compile(
    r"^lj_digital_(active|receptive)_(\d{2}-\d{2}-\d{4})\.csv$", re.I
)


def get_default_dates() -> Tuple[str, str]:
    """Retorna (início, fim) em YYYY-MM-DD: d-3 e d-1."""
    hoje = datetime.today()
    data_inicial = (hoje - timedelta(days=3)).strftime("%Y-%m-%d")
    data_final = (hoje - timedelta(days=1)).strftime("%Y-%m-%d")
    return data_inicial, data_final


def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_date_range(start_date_str: str, end_date_str: str) -> bool:
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
    return start_date <= end_date


def add_loja_digital_date_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--data-inicio",
        dest="data_inicio",
        metavar="YYYY-MM-DD",
        help="Início do período (use com --data-fim). Padrão: d-3 (como no extract).",
    )
    parser.add_argument(
        "--data-fim",
        dest="data_fim",
        metavar="YYYY-MM-DD",
        help="Fim do período (use com --data-inicio). Padrão: d-1 (como no extract).",
    )


def resolve_date_range_cli(args: argparse.Namespace) -> Tuple[str, str]:
    """
    Resolve (start, end) YYYY-MM-DD a partir de --data-inicio/--data-fim ou padrão extract.
    """
    di, df = getattr(args, "data_inicio", None), getattr(args, "data_fim", None)
    if di and df:
        if not validate_date(di):
            raise ValueError("data_inicio inválida. Use YYYY-MM-DD.")
        if not validate_date(df):
            raise ValueError("data_fim inválida. Use YYYY-MM-DD.")
        if not validate_date_range(di, df):
            raise ValueError("data_inicio deve ser <= data_fim.")
        return di, df
    if di or df:
        raise ValueError("Informe --data-inicio e --data-fim juntos.")
    return get_default_dates()


def _files_in_range(root: str, pattern, start: str, end: str) -> List[str]:
    ds = datetime.strptime(start, "%Y-%m-%d").date()
    de = datetime.strptime(end, "%Y-%m-%d").date()
    out: List[str] = []
    for path, _, names in os.walk(root):
        for name in names:
            m = pattern.match(name)
            if not m:
                continue
            file_d = datetime.strptime(m.group(2), "%d-%m-%Y").date()
            if ds <= file_d <= de:
                out.append(os.path.join(path, name))
    return sorted(out)


def list_rawdata_xlsx_for_range(rawdata_root: str, start: str, end: str) -> List[str]:
    """Arquivos lj_digital_*_DD-MM-YYYY.xlsx cuja data está em [start, end]."""
    return _files_in_range(rawdata_root, LJ_DIGITAL_XLSX_RE, start, end)


def list_tratado_csv_for_range(tratado_root: str, start: str, end: str) -> List[str]:
    """Arquivos lj_digital_*_DD-MM-YYYY.csv cuja data está em [start, end]."""
    return _files_in_range(tratado_root, LJ_DIGITAL_CSV_RE, start, end)
