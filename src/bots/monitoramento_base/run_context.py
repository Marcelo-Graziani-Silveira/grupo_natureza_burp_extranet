"""
Contexto compartilhado do pipeline monitoramento_base: resolução de ciclos e nomes de arquivos.
Alinhado ao extract (padrão: ontem = d-1; mesma regra de ciclos que ciclos_db + fallback).
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import List, Sequence, Tuple

from utils.ciclos import (
    get_cycle_number,
    get_previous_cycle,
    get_year_from_ciclo,
    yyyymmdd_to_dt,
    ciclos_dict,
)
from _Modulo_natureza import ciclos_db


def add_pipeline_date_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--dia", type=str, help="Data de referência YYYY-MM-DD (ex.: ciclo de captação)")
    parser.add_argument("--ciclo", type=str, help="Ciclo direto YYYYMM (ex.: 202511)")
    parser.add_argument(
        "--data-inicio",
        type=str,
        metavar="YYYY-MM-DD",
        help="Com --data-fim: reprocessa todos os dias no intervalo (união de ciclos)",
    )
    parser.add_argument(
        "--data-fim",
        type=str,
        metavar="YYYY-MM-DD",
        help="Com --data-inicio: fim do intervalo (inclusivo)",
    )


def _ref_date_default() -> date:
    return (datetime.today() - timedelta(days=1)).date()


def parse_ref_date(s: str) -> date:
    return yyyymmdd_to_dt(s).date()


def resolve_ciclos_api(args: argparse.Namespace) -> List[str]:
    """
    Retorna lista de ciclos YYYYMM conforme argumentos (mutuamente exclusivos: dia/ciclo vs intervalo).
    """
    has_interval = getattr(args, "data_inicio", None) and getattr(args, "data_fim", None)
    if has_interval:
        if args.dia or args.ciclo:
            raise ValueError("Use --data-inicio/--data-fim ou --dia/--ciclo, não ambos.")
        return ciclos_db.ciclos_union_no_intervalo_datas(args.data_inicio, args.data_fim)
    if getattr(args, "data_inicio", None) or getattr(args, "data_fim", None):
        raise ValueError("Informe --data-inicio e --data-fim juntos.")

    if args.dia and args.ciclo:
        raise ValueError("Use apenas --dia ou --ciclo.")
    if args.ciclo:
        return [args.ciclo.strip()]
    if args.dia:
        return ciclos_db.ciclos_para_extracao_por_referencia(parse_ref_date(args.dia))
    return ciclos_db.ciclos_para_extracao_por_referencia(_ref_date_default())


def get_datas_para_endpoint(ciclo_api: str) -> Tuple[str, str]:
    """(startCurrentDate, endCurrentDate) em YYYY-MM-DD; banco primeiro, depois ciclos_dict."""
    pair = ciclos_db.get_datas_intervalo_ciclo(ciclo_api)
    if pair:
        return pair[0], pair[1]
    if ciclo_api in ciclos_dict:
        return ciclos_dict[ciclo_api]["ini"], ciclos_dict[ciclo_api]["fim"]
    raise KeyError(f"Ciclo {ciclo_api} sem datas no banco nem em ciclos_dict.")


def rawdata_xlsx_basename(ciclo_api: str) -> str:
    return f"vd_monitoramento_pdv_{get_cycle_number(ciclo_api)}-{get_year_from_ciclo(ciclo_api)}.xlsx"


def tratado_csv_basename(ciclo_api: str) -> str:
    return f"vd_monitoramento_pdv_{get_cycle_number(ciclo_api)}-{get_year_from_ciclo(ciclo_api)}.csv"


def paths_rawdata_for_ciclos(rawdata_dir: Path, ciclos: Sequence[str]) -> List[str]:
    out = []
    for c in ciclos:
        p = rawdata_dir / rawdata_xlsx_basename(c)
        if p.is_file():
            out.append(str(p))
    return out


def paths_tratado_for_ciclos(tratado_dir: Path, ciclos: Sequence[str]) -> List[str]:
    out = []
    for c in ciclos:
        p = tratado_dir / tratado_csv_basename(c)
        if p.is_file():
            out.append(str(p))
    return out


def require_all_rawdata_exist(rawdata_dir: Path, ciclos: Sequence[str]) -> List[str]:
    missing = []
    for c in ciclos:
        if not (rawdata_dir / rawdata_xlsx_basename(c)).is_file():
            missing.append(rawdata_xlsx_basename(c))
    if missing:
        raise FileNotFoundError(
            f"Arquivos ausentes em rawdata ({rawdata_dir}): {', '.join(missing)}"
        )
    return [str(rawdata_dir / rawdata_xlsx_basename(c)) for c in ciclos]


def require_all_tratado_exist(tratado_dir: Path, ciclos: Sequence[str]) -> List[str]:
    missing = []
    for c in ciclos:
        if not (tratado_dir / tratado_csv_basename(c)).is_file():
            missing.append(tratado_csv_basename(c))
    if missing:
        raise FileNotFoundError(
            f"Arquivos ausentes em tratado ({tratado_dir}): {', '.join(missing)}"
        )
    return [str(tratado_dir / tratado_csv_basename(c)) for c in ciclos]


def previous_cycle_dates_for_params(ciclo_api: str) -> Tuple[str, str]:
    prev = get_previous_cycle(ciclo_api)
    return get_datas_para_endpoint(prev)
