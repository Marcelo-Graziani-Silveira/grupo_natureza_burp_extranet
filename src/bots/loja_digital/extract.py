"""
Extrator de dados da Extranet Loja Digital

Como usar:
    python -m bots.loja_digital.extract [start_date end_date]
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
    endpoint = Endpoint(
        label="loja_digital",
        route="https://gi-lojadigital.prd.franqueado.grupoboticario.digital/performance-indicators",
        key="sAO3i5LOxf8qQ4BfPcmf6COSTGSnUIR1k8dpskQ7",
        params={
            "aggregation": "pdv",
            "orderBy": "customerReferred",
            "order": "DESC",
            "numPage": "1",
            "numRows": "7",
            "years": dates["years"],
            "pillars": "Todos",
            "startCurrentDate": dates["startCurrentDate"],
            "endCurrentDate": dates["endCurrentDate"],
            "startPreviousDate": dates["startPreviousDate"],
            "endPreviousDate": dates["endPreviousDate"],
            "calendarType": "calendar",
            "previousPeriodCycleType": "retail-year",
            "previousPeriodCalendarType": "retail-year",
            "hour": "00:00+-+23:00",
            "separationType": "businessDays",
            "download": "true"
        }
    )

    # Execução do download
    paths = setup_download_paths(
        subdirname='extranet_loja_digital',
        extradirs=['rawdata_hist', 'tratado_hist']
    )
    download([endpoint], paths['rawdata'])


if __name__ == "__main__":
    main()
