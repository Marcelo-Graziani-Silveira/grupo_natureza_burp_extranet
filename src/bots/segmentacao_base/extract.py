"""
Extrator de dados da Extranet Venda Direta Segmentação Base

Usage:
  python extract.py [start_date end_date]

Formato das datas: YYYY-MM-DD
Se não fornecer argumentos, usa os últimos 7 dias
"""

from extranet.endpoints import Endpoint
from utils.path import setup_download_paths
from extranet.downloader import download
from utils.args import parse_date_args
from utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    # Obtém as datas a partir da linha de comando ou usa padrão
    dates = parse_date_args()

    # Configuração do endpoint
    # https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-status?aggregation=all&years=2025&pillars=Todos&startCurrentCycle=202510&endCurrentCycle=202510&startPreviousCycle=202410&endPreviousCycle=202410&startCurrentDate=2025-06-30&endCurrentDate=2025-07-20&startPreviousDate=2024-07-01&endPreviousDate=2024-07-21&pdvs=20022&calendarType=cycle&previousPeriodCycleType=retail-year&previousPeriodCalendarType=retail-year&hour=00:00+-+14:00&separationType=businessDays&download=true
    # Configuração do endpoint
    endpoint = Endpoint(
        label="segmentacao_base",
        route="base-status",
        params={
            "aggregation": "all",
            "years": "2025",
            "pillars": "Todos",
            "startCurrentCycle": "202510",
            "endCurrentCycle": "202510",
            "startPreviousCycle": "202410",
            "endPreviousCycle": "202410",
            "startCurrentDate": "2025-06-30",
            "endCurrentDate": "2025-07-20",
            "startPreviousDate": "2024-07-01",
            "endPreviousDate": "2024-07-21",
            "pdvs": "20022",
            "calendarType": "cycle",
            "previousPeriodCycleType": "retail-year",
            "previousPeriodCalendarType": "retail-year",
            "hour": "00:00+-+14:00",
            "separationType": "businessDays",
            "download": "true"
        }
    )

    # Execução do download
    paths = setup_download_paths(
        subdirname='extranet_segmentacao_base',
        extradirs=['rawdata_hist', 'tratado_hist']
    )
    download([endpoint], paths['rawdata'])


if __name__ == "__main__":
    main()
