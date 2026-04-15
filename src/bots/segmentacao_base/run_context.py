"""
Contexto compartilhado segmentacao_base: ciclos a processar e nomes de arquivo.

Padrão (sem argumentos): mesma regra do extract — referência d-1 e ciclos via
rawdata.ciclos (ciclos_para_extracao_por_referencia), com fallback para utils.ciclos.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import List

from _Modulo_natureza import ciclos_db
from utils.ciclos import ciclos_dict, get_previous_cycle, yyyymmdd_to_dt
from utils.ciclos import get_cycle_number, get_year_from_ciclo


def xlsx_basename_for_ciclo_api(ciclo_api: str) -> str:
    """Ex.: 202602 -> vd_segmentacao_base_02-2026.xlsx"""
    return f"vd_segmentacao_base_{get_cycle_number(ciclo_api)}-{get_year_from_ciclo(ciclo_api)}.xlsx"


def csv_basename_for_ciclo_api(ciclo_api: str) -> str:
    return xlsx_basename_for_ciclo_api(ciclo_api).replace(".xlsx", ".csv")


def normalize_ciclo_arg(ciclo_raw: str) -> str:
    """Aceita YYYYMM ou valor da tabela (ex. MM/YYYY)."""
    api = ciclos_db.normalize_ciclo_para_api(ciclo_raw.strip())
    if not api:
        raise ValueError(f"Ciclo inválido ou não reconhecido: {ciclo_raw!r}")
    return api


def add_segmentacao_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--dia", type=str, metavar="YYYY-MM-DD", help="Data de referência (ciclos d-12 e d, via banco)")
    parser.add_argument("--ciclo", type=str, help="Ciclo único (YYYYMM ou MM/YYYY)")
    parser.add_argument(
        "--data-inicio",
        dest="data_inicio",
        metavar="YYYY-MM-DD",
        help="Início do período (use com --data-fim); união dos ciclos do intervalo",
    )
    parser.add_argument(
        "--data-fim",
        dest="data_fim",
        metavar="YYYY-MM-DD",
        help="Fim do período (use com --data-inicio)",
    )


def resolve_ciclos_api_list(args: argparse.Namespace) -> List[str]:
    """
    Retorna lista de ciclos em formato YYYYMM (ordem preservada, sem duplicatas).
    Prioridade: --ciclo > --dia > --data-inicio/--data-fim > padrão (d-1).
    """
    if getattr(args, "ciclo", None):
        return [normalize_ciclo_arg(args.ciclo)]

    if getattr(args, "dia", None):
        return ciclos_db.ciclos_para_extracao_por_referencia(yyyymmdd_to_dt(args.dia))

    di, df = getattr(args, "data_inicio", None), getattr(args, "data_fim", None)
    if di and df:
        return ciclos_db.ciclos_union_no_intervalo_datas(di, df)
    if di or df:
        raise ValueError("Informe --data-inicio e --data-fim juntos.")

    ref = datetime.now() - timedelta(days=1)
    return ciclos_db.ciclos_para_extracao_por_referencia(ref)


def expected_rawdata_paths(rawdata_dir: str | Path, ciclos: List[str]) -> List[Path]:
    base = Path(rawdata_dir)
    return [base / xlsx_basename_for_ciclo_api(c) for c in ciclos]


def expected_tratado_paths(tratado_dir: str | Path, ciclos: List[str]) -> List[Path]:
    base = Path(tratado_dir)
    return [base / csv_basename_for_ciclo_api(c) for c in ciclos]


def get_ciclo_date_bounds(ciclo_api: str) -> tuple[str, str]:
    """Datas YYYY-MM-DD para startCurrentDate / endCurrentDate na API."""
    db = ciclos_db.get_datas_intervalo_ciclo(ciclo_api)
    if db:
        return db[0], db[1]
    if ciclo_api in ciclos_dict:
        d = ciclos_dict[ciclo_api]
        return d["ini"], d["fim"]
    raise ValueError(f"Ciclo {ciclo_api!r} sem intervalo no banco (rawdata.ciclos) nem no dicionário legado.")


def previous_ciclo_api_for_request(ciclo_api: str) -> str:
    """Ciclo anterior (mesma ordem de data_inicio em rawdata.ciclos) ou fallback get_previous_cycle."""
    rows = ciclos_db.get_ciclos_todos()
    apis: List[str] = []
    for r in rows:
        a = ciclos_db.normalize_ciclo_para_api(r["ciclo"])
        if a:
            apis.append(a)
    try:
        i = apis.index(ciclo_api)
        if i > 0:
            return apis[i - 1]
    except ValueError:
        pass
    return get_previous_cycle(ciclo_api)
