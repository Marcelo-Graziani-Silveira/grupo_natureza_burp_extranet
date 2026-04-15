"""
Extrator de dados da Extranet Venda Direta Segmentação Base

Ciclos e intervalos de datas dos filtros da API: prioridade rawdata.ciclos (ciclos_db),
com fallback para utils.ciclos.ciclos_dict.

Modos de uso:
    Padrão (sem argumentos): Extrai dados do ciclo correspondente à data de ontem (d-1)
    --dia: data de referência YYYY-MM-DD (regra data-12 + data, igual ao padrão)
    --ciclo: ciclo direto YYYYMM
    --data-inicio + --data-fim: união de ciclos de cada dia no intervalo (reprocessamento)

Exemplos:
    python -m bots.monitoramento_base.extract
    python -m bots.monitoramento_base.extract --dia 2025-08-25
    python -m bots.monitoramento_base.extract --ciclo 202511
    python -m bots.monitoramento_base.extract --data-inicio 2026-01-01 --data-fim 2026-01-15
"""

import argparse
import sys

from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.ciclos import get_cycle_number, get_year_from_ciclo, get_previous_cycle
from utils.logger import setup_logger

from bots.monitoramento_base.run_context import (
    add_pipeline_date_args,
    resolve_ciclos_api,
    get_datas_para_endpoint,
    previous_cycle_dates_for_params,
)

logger = setup_logger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Extrator de dados de monitoramento de base por PDV",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    add_pipeline_date_args(parser)
    args = parser.parse_args()

    logger.info("Iniciando extração de dados de monitoramento de base")

    try:
        ciclos = resolve_ciclos_api(args)
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)

    if not ciclos:
        logger.error("Nenhum ciclo válido encontrado. Verifique os parâmetros informados.")
        sys.exit(1)

    logger.info(f"Ciclos selecionados: {ciclos}")

    endpoints = []
    for ciclo in ciclos:
        logger.info(f"Configurando endpoint para o ciclo {ciclo}")
        try:
            start_cur, end_cur = get_datas_para_endpoint(ciclo)
            start_prev, end_prev = previous_cycle_dates_for_params(ciclo)
        except KeyError as e:
            logger.error(str(e))
            sys.exit(1)

        endpoints.append(
            Endpoint(
                label="monitoramento_base",
                filename=f"vd_monitoramento_pdv_{get_cycle_number(ciclo)}-{get_year_from_ciclo(ciclo)}.xlsx",
                route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-monitoring-by-pdv",
                key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5",
                params={
                    "orderBy": "pdv",
                    "order": "DESC",
                    "aggregation": "pdv",
                    "numRows": "7",
                    "numPage": "1",
                    "years": get_year_from_ciclo(ciclo),
                    "pillars": "Todos",
                    "startCurrentCycle": ciclo,
                    "endCurrentCycle": ciclo,
                    "startPreviousCycle": get_previous_cycle(ciclo),
                    "endPreviousCycle": get_previous_cycle(ciclo),
                    "startCurrentDate": start_cur,
                    "endCurrentDate": end_cur,
                    "startPreviousDate": start_prev,
                    "endPreviousDate": end_prev,
                    "calendarType": "cycle",
                    "previousPeriodCycleType": "retail-year",
                    "previousPeriodCalendarType": "retail-year",
                    "hour": "00:00+-+23:00",
                    "separationType": "businessDays",
                    "download": "true",
                },
            )
        )

    logger.info("Iniciando processo de download")
    try:
        download(endpoints)
        logger.info("Download concluído com sucesso")
    except Exception as e:
        logger.error(f"Erro durante o download: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
