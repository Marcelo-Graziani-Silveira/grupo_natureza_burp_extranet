"""Contexto compartilhado mar_reposicao: datas de arquivo_origem e intervalo de backfill."""

from __future__ import annotations

import argparse
import os
import re
from datetime import date, datetime
from typing import List, Optional, Tuple

REPOSICAO_CSV_RE = re.compile(r"^relatorio_reposicao(\d{8})\.csv$", re.I)


def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_date_range_ordered(start_date_str: str, end_date_str: str) -> bool:
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
    return start_date <= end_date


def resolve_data_ref(data_ref: Optional[str]) -> date:
    """Data de referencia para arquivo_origem (padrao: hoje)."""
    if not data_ref:
        return date.today()
    s = data_ref.strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"data_ref invalida: {data_ref!r}. Use YYYY-MM-DD ou DD-MM-YYYY.")


def arquivo_origem_for_date(d: date) -> str:
    return f"relatorio_reposicao{d.strftime('%Y%m%d')}.csv"


def add_data_ref_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--data-ref",
        dest="data_ref",
        metavar="YYYY-MM-DD",
        default=None,
        help="Data do snapshot (arquivo_origem relatorio_reposicaoYYYYMMDD.csv). Padrao: hoje.",
    )


def add_date_range_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--data-inicio",
        dest="data_inicio",
        metavar="YYYY-MM-DD",
        help="Inicio do intervalo de CSVs em tratado (use com --data-fim).",
    )
    parser.add_argument(
        "--data-fim",
        dest="data_fim",
        metavar="YYYY-MM-DD",
        help="Fim do intervalo de CSVs em tratado (use com --data-inicio).",
    )


def resolve_date_range_cli(args: argparse.Namespace) -> Optional[Tuple[str, str]]:
    di, df = getattr(args, "data_inicio", None), getattr(args, "data_fim", None)
    if di and df:
        if not validate_date(di):
            raise ValueError("data_inicio invalida. Use YYYY-MM-DD.")
        if not validate_date(df):
            raise ValueError("data_fim invalida. Use YYYY-MM-DD.")
        if not validate_date_range_ordered(di, df):
            raise ValueError("data_inicio deve ser <= data_fim.")
        return di, df
    if di or df:
        raise ValueError("Informe --data-inicio e --data-fim juntos.")
    return None


def list_tratado_csv_for_range(tratado_root: str, start: str, end: str) -> List[str]:
    """CSVs relatorio_reposicaoYYYYMMDD.csv cuja data no nome esta em [start, end]."""
    ds = datetime.strptime(start, "%Y-%m-%d").date()
    de = datetime.strptime(end, "%Y-%m-%d").date()
    out: List[str] = []
    for path, _, names in os.walk(tratado_root):
        for name in names:
            m = REPOSICAO_CSV_RE.match(name)
            if not m:
                continue
            d = datetime.strptime(m.group(1), "%Y%m%d").date()
            if ds <= d <= de:
                out.append(os.path.join(path, name))
    return sorted(out)


def list_tratado_csv_today(tratado_root: str) -> List[str]:
    from utils.file_interactions import list_file_today

    return [
        p
        for p in list_file_today(tratado_root)
        if REPOSICAO_CSV_RE.match(os.path.basename(p))
    ]
