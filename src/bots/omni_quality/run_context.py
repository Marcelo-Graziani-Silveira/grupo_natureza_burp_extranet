"""
Contexto compartilhado omni_quality: intervalo de datas e nome do arquivo gerado pelo extract.

Padrão do extract (sem argumentos): primeiro dia do mês de d-1 até ontem (d-1).
No dia 1º, d-1 cai no mês anterior, então o padrão fecha o mês anterior completo.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Tuple

from _Modulo_natureza import ciclos_db


def get_default_dates() -> Tuple[str, str]:
    """Primeiro dia do mês de d-1 até ontem (d-1), formato YYYY-MM-DD.

    Ancorado no mês de d-1 (a data de fim), não no mês de hoje, garantindo
    início <= fim. No dia 1º, d-1 cai no mês anterior, então o padrão vira o
    mês anterior completo (ex.: rodando em 01/06 -> 01/05 a 31/05), em vez de
    gerar início > fim (que dispararia a validação em resolve_date_range).
    """
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    first_day_of_month = yesterday.replace(day=1)
    return first_day_of_month.strftime("%Y-%m-%d"), yesterday.strftime("%Y-%m-%d")


def add_omni_date_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--data-inicio",
        dest="data_inicio",
        metavar="YYYY-MM-DD",
        help="Início do período (use junto de --data-fim)",
    )
    parser.add_argument(
        "--data-fim",
        dest="data_fim",
        metavar="YYYY-MM-DD",
        help="Fim do período (use junto de --data-inicio)",
    )
    parser.add_argument(
        "start_date",
        nargs="?",
        help="(Legado) Data início YYYY-MM-DD",
    )
    parser.add_argument(
        "end_date",
        nargs="?",
        help="(Legado) Data fim YYYY-MM-DD",
    )
    parser.add_argument(
        "--usar-ciclos-db",
        action="store_true",
        help="Ajusta início/fim ao menor/maior intervalo dos ciclos em rawdata.ciclos que interceptam o período",
    )


def resolve_date_range(args: argparse.Namespace) -> Tuple[str, str]:
    """
    Retorna (data_inicio, data_fim) YYYY-MM-DD.
    Prioridade: --data-inicio/--data-fim > posicionais > padrão (1º do mês .. d-1).
    """
    if getattr(args, "data_inicio", None) and getattr(args, "data_fim", None):
        start, end = args.data_inicio.strip(), args.data_fim.strip()
    elif getattr(args, "data_inicio", None) or getattr(args, "data_fim", None):
        raise ValueError("Informe --data-inicio e --data-fim juntos.")
    elif args.start_date and args.end_date:
        start, end = args.start_date.strip(), args.end_date.strip()
    elif args.start_date or args.end_date:
        raise ValueError("Informe start_date e end_date posicionais juntos, ou use --data-inicio/--data-fim.")
    else:
        start, end = get_default_dates()

    validate_date(start)
    validate_date(end)
    if datetime.strptime(start, "%Y-%m-%d") > datetime.strptime(end, "%Y-%m-%d"):
        raise ValueError("Data de início deve ser anterior ou igual à data de fim.")

    if getattr(args, "usar_ciclos_db", False):
        start, end = expand_range_with_ciclos_db(start, end)

    return start, end


def validate_date(date_str: str) -> None:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as e:
        raise ValueError(f"Data inválida (use YYYY-MM-DD): {date_str}") from e


def expand_range_with_ciclos_db(data_inicio: str, data_fim: str) -> Tuple[str, str]:
    """Usa ciclos em rawdata.ciclos que interceptam [data_inicio, data_fim] para expandir ao span coberto."""
    rows = ciclos_db.get_ciclos_entre_datas(data_inicio, data_fim)
    if not rows:
        return data_inicio, data_fim
    starts = []
    ends = []
    for r in rows:
        starts.append(datetime.strptime(r["data_inicio"], "%Y-%m-%d").date())
        ends.append(datetime.strptime(r["data_fim"], "%Y-%m-%d").date())
    return min(starts).strftime("%Y-%m-%d"), max(ends).strftime("%Y-%m-%d")


def filename_for_range(end_date_str: str) -> str:
    """Nome do xlsx gerado pelo extract: omni_qual_MM-YYYY.xlsx a partir da data fim."""
    end_current = datetime.strptime(end_date_str, "%Y-%m-%d")
    month = end_current.strftime("%m")
    year = end_current.strftime("%Y")
    return f"omni_qual_{month}-{year}.xlsx"


def csv_basename_for_range(end_date_str: str) -> str:
    return filename_for_range(end_date_str).replace(".xlsx", ".csv")


def require_rawdata_file(rawdata_dir: Path, end_date_str: str) -> str:
    name = filename_for_range(end_date_str)
    p = rawdata_dir / name
    if not p.is_file():
        raise FileNotFoundError(f"Arquivo ausente em rawdata: {p}")
    return str(p)


def require_tratado_file(tratado_dir: Path, end_date_str: str) -> str:
    name = csv_basename_for_range(end_date_str)
    p = tratado_dir / name
    if not p.is_file():
        raise FileNotFoundError(f"Arquivo ausente em tratado: {p}")
    return str(p)
