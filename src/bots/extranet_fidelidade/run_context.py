"""
Contexto compartilhado extranet_fidelidade: datas alinhadas ao extract.

Padrão (sem argumentos): janela de d-3 a d-1 (três dias, mesmo recorte do extract).
"""

from __future__ import annotations

import argparse
import os
import re
from datetime import date, datetime, timedelta
from typing import List, Optional, Tuple

FIDELIDADE_XLSX_RE = re.compile(r"^fidelidade_(\d{2}-\d{2}-\d{4})\.xlsx$", re.I)
FIDELIDADE_CSV_RE = re.compile(r"^fidelidade_(\d{2}-\d{2}-\d{4})\.csv$", re.I)
# Penetração GI: nome fidelidade_penetracao_<dd-mm-aaaa> — grupo1 na data = DD-MM-AAAA
# (deve coincidir com %d-%m-%Y no extract; coluna banco aaaa-mm-dd vem do transform)
FIDELIDADE_PENETRACAO_XLSX_RE = re.compile(
    r"^fidelidade_penetra(?:cao|ção)_(\d{2}-\d{2}-\d{4})\.xlsx$",
    re.I,
)
FIDELIDADE_PENETRACAO_CSV_RE = re.compile(
    r"^fidelidade_penetra(?:cao|ção)_(\d{2}-\d{2}-\d{4})\.csv$",
    re.I,
)


def get_default_dates() -> Tuple[str, str]:
    """Intervalo YYYY-MM-DD [d-3, d-1], igual ao extract padrão."""
    hoje = datetime.today()
    data_inicial = (hoje - timedelta(days=3)).strftime("%Y-%m-%d")
    data_final = (hoje - timedelta(days=1)).strftime("%Y-%m-%d")
    return data_inicial, data_final


def calendar_d_minus_3_iso() -> str:
    """Data (AAAA-MM-DD) do relatório em d-3, usando calendário local da máquina (mesma base do extract padrão)."""
    return (date.today() - timedelta(days=3)).strftime("%Y-%m-%d")


def cupom_xlsx_basename_to_iso(basename: str) -> Optional[str]:
    """AAA-MM-DD extraído de ``fidelidade_DD-MM-AAAA.xlsx``, ou None se o nome não bater."""
    m = FIDELIDADE_XLSX_RE.match(basename)
    if not m:
        return None
    d = datetime.strptime(m.group(1), "%d-%m-%Y").date()
    return d.strftime("%Y-%m-%d")


def penetracao_xlsx_basename_to_iso(basename: str) -> Optional[str]:
    """AAA-MM-DD extraído de ``fidelidade_penetracao_*`` / ``fidelidade_penetração_*``, ou None."""
    m = FIDELIDADE_PENETRACAO_XLSX_RE.match(basename)
    if not m:
        return None
    d = datetime.strptime(m.group(1), "%d-%m-%Y").date()
    return d.strftime("%Y-%m-%d")


def is_opcional_layout_d3(file_date_iso: Optional[str]) -> bool:
    """
    Planilha cujo período no nome corresponde ao **d-3 em calendário** (hoje − 3):
    se faltarem abas obrigatórias, o fluxo pode ignorar sem contar falha.
    Demais dias (ex.: d-2, d-1 na janela padrão) exigem FILTROS, CP, PDV e CONSULTOR.
    """
    if not file_date_iso:
        return False
    return file_date_iso == calendar_d_minus_3_iso()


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


def add_fidelidade_date_args(parser: argparse.ArgumentParser) -> None:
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
    """Resolve (início, fim) para transform/load/validador; padrão d-3 … d-1."""
    di, df = getattr(args, "data_inicio", None), getattr(args, "data_fim", None)
    if di and df:
        if not validate_date(di):
            raise ValueError("data_inicio inválida. Use YYYY-MM-DD.")
        if not validate_date(df):
            raise ValueError("data_fim inválida. Use YYYY-MM-DD.")
        if not validate_date_range_ordered(di, df):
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
            file_d = datetime.strptime(m.group(1), "%d-%m-%Y").date()
            if ds <= file_d <= de:
                out.append(os.path.join(path, name))
    return sorted(out)


def list_rawdata_xlsx_for_range(rawdata_root: str, start: str, end: str) -> List[str]:
    return _files_in_range(rawdata_root, FIDELIDADE_XLSX_RE, start, end)


def list_rawdata_distrib_penetracao_xlsx_for_range(
    rawdata_root: str, start: str, end: str
) -> List[str]:
    """Arquivos `fidelidade_penetracao_*.xlsx` (e legado `fidelidade_penetração_*.xlsx`) em rawdata."""
    return _files_in_range(rawdata_root, FIDELIDADE_PENETRACAO_XLSX_RE, start, end)


def list_tratado_distrib_penetracao_csv_for_range(
    tratado_pdv_dir: str, tratado_consultor_dir: str, start: str, end: str
) -> Tuple[List[str], List[str]]:
    """CSVs GI penetração nas pastas tratado_pdv / tratado_consultor `*_distrib_penetracao`."""
    return (
        _files_in_range(tratado_pdv_dir, FIDELIDADE_PENETRACAO_CSV_RE, start, end),
        _files_in_range(tratado_consultor_dir, FIDELIDADE_PENETRACAO_CSV_RE, start, end),
    )


def list_tratado_csv_for_range(tratado_root: str, start: str, end: str) -> List[str]:
    return _files_in_range(tratado_root, FIDELIDADE_CSV_RE, start, end)
