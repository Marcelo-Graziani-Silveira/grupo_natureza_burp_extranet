"""
Extrator de dados da Extranet Venda Direta Segmentação Base

Ciclos e intervalos de datas: prioridade rawdata.ciclos (_Modulo_natureza.ciclos_db),
com fallback para utils.ciclos quando necessário.

Modos:
    Padrão: ciclos para d-1 (regra d-12 / d), via banco
    --dia YYYY-MM-DD: mesma regra para essa data
    --ciclo: um ciclo (YYYYMM ou MM/YYYY)
    --data-inicio / --data-fim: união dos ciclos que interceptam o intervalo
"""

import argparse
import sys

from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.ciclos import get_cycle_number, get_year_from_ciclo
from utils.logger import setup_logger

from bots.segmentacao_base.run_context import (
    add_segmentacao_args,
    resolve_ciclos_api_list,
    xlsx_basename_for_ciclo_api,
    get_ciclo_date_bounds,
    previous_ciclo_api_for_request,
)

logger = setup_logger(__name__)


def _build_endpoint(ciclo: str) -> Endpoint:
    prev = previous_ciclo_api_for_request(ciclo)
    ini_c, fim_c = get_ciclo_date_bounds(ciclo)
    ini_p, fim_p = get_ciclo_date_bounds(prev)

    return Endpoint(
        label="segmentacao_base",
        filename=xlsx_basename_for_ciclo_api(ciclo),
        route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-status",
        key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5",
        params={
            "aggregation": "all",
            "years": get_year_from_ciclo(ciclo),
            "pillars": "Todos",
            "startCurrentCycle": ciclo,
            "endCurrentCycle": ciclo,
            "startPreviousCycle": prev,
            "endPreviousCycle": prev,
            "startCurrentDate": ini_c,
            "endCurrentDate": fim_c,
            "startPreviousDate": ini_p,
            "endPreviousDate": fim_p,
            "calendarType": "cycle",
            "previousPeriodCycleType": "retail-year",
            "previousPeriodCalendarType": "retail-year",
            "hour": "00:00+-+23:00",
            "separationType": "businessDays",
            "download": "true",
        },
    )


def main():
    parser = argparse.ArgumentParser(
        description="Extrator de dados de segmentação de base por PDV",
        epilog=(
            "Exemplos:\n"
            "  python -m bots.segmentacao_base.extract\n"
            "  python -m bots.segmentacao_base.extract --dia 2025-08-25\n"
            "  python -m bots.segmentacao_base.extract --ciclo 202511\n"
            "  python -m bots.segmentacao_base.extract --data-inicio 2026-01-01 --data-fim 2026-03-01"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    add_segmentacao_args(parser)
    args = parser.parse_args()

    logger.info("Iniciando extração de dados de segmentação de base")

    try:
        ciclos = resolve_ciclos_api_list(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    logger.info("Ciclos a extrair (%s): %s", len(ciclos), ciclos)

    if not ciclos:
        logger.error("Nenhum ciclo válido encontrado.")
        sys.exit(1)

    endpoints = []
    for ciclo in ciclos:
        logger.info("Endpoint ciclo %s (%s)", ciclo, xlsx_basename_for_ciclo_api(ciclo))
        try:
            endpoints.append(_build_endpoint(ciclo))
        except ValueError as e:
            logger.error("Falha ao montar parâmetros do ciclo %s: %s", ciclo, e)
            sys.exit(1)

    logger.info("Iniciando download de %s arquivo(s)", len(endpoints))
    try:
        download(endpoints)
        logger.info("Download concluído com sucesso")
    except Exception as e:
        logger.error("Erro durante o download: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
