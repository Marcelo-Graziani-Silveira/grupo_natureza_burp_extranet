"""
Extrator de dados da Extranet Venda Direta Segmentação Base

Como usar:
    python -m bots.segmentacao_base.extract [start_date end_date]
"""

from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.args import get_dates_from_argv, parse_ciclos
from utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    # Obtém as datas a partir da linha de comando ou usa padrão
    dates = get_dates_from_argv()
    ciclo = parse_ciclos(dates)

    endpoints = [
        Endpoint(
        label="extranet_monitoramento_base",
        route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-monitoring-by-pdv",
        key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5",
        params={
            "orderBy": "pdv",
            "order": "DESC",
            "aggregation": "pdv",
            "numRows": "7",
            "numPage": "1",
            "years": dates["years"],
            "pillars": "Todos",
            "startCurrentCycle": ciclo["startCurrentCycle"],
            "endCurrentCycle": ciclo["endCurrentCycle"],
            "startPreviousCycle": ciclo["startPreviousCycle"],
            "endPreviousCycle": ciclo["endPreviousCycle"],
            "startCurrentDate": dates["startCurrentDate"],
            "endCurrentDate": dates["endCurrentDate"],
            "startPreviousDate": dates["startPreviousDate"],
            "endPreviousDate": dates["endPreviousDate"],
            "calendarType": "cycle",
            "previousPeriodCycleType": "retail-year",
            "previousPeriodCalendarType": "retail-year",
            "hour": "00:00+-+23:00",
            "separationType": "businessDays",
            "download": "true"
        }),
    ] + [
        Endpoint(
        label="extranet_segmentacao_base",
        route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-status",
        key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5",
        params={
            "aggregation": "all",
            "years": dates["years"],
            "pillars": "Todos",
            "startCurrentCycle": ciclo["startCurrentCycle"],
            "endCurrentCycle": ciclo["endCurrentCycle"],
            "startPreviousCycle": ciclo["startPreviousCycle"],
            "endPreviousCycle": ciclo["endPreviousCycle"],
            "startCurrentDate": dates["startCurrentDate"],
            "endCurrentDate": dates["endCurrentDate"],
            "startPreviousDate": dates["startPreviousDate"],
            "endPreviousDate": dates["endPreviousDate"],
            "pdvs": pdv,
            "calendarType": "cycle",
            "previousPeriodCycleType": "retail-year",
            "previousPeriodCalendarType": "retail-year",
            "hour": "00:00+-+14:00",
            "separationType": "businessDays",
            "download": "true"
        }) for pdv in ['20022', '22628']
    ]

    # Execução do download
    download(endpoints)


if __name__ == "__main__":
    main()
