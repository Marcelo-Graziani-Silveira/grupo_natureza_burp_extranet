"""
Exemplo real de uso do sistema Extranet refatorado
Baseado no bot loja_digital/extract.py mas usando a nova arquitetura
"""
from extranet.endpoints import Endpoint
from utils.path import setup_download_paths
from extranet.downloader import download
from utils.logger import setup_logger
logger = setup_logger(__name__)


def main():
    paths = setup_download_paths(
        subdirname='extranet_loja_digital',
        extradirs=[
            'rawdata_hist',
            'tratado_hist',
        ]
    )
    savepath = paths['rawdata']

    endpoint = Endpoint(
        label = "loja_digital",
        route = "performance-indicators",
        params = {
            "aggregation":"pdv",
            "orderBy":"customerReferred",
            "order":"DESC",
            "numPage":"1",
            "numRows":"7",
            "years":"2025",
            "pillars":"Todos",
            "startCurrentDate":"2025-07-01",
            "endCurrentDate":"2025-07-07",
            "startPreviousDate":"2024-07-02",
            "endPreviousDate":"2024-07-07",
            "calendarType":"calendar",
            "previousPeriodCycleType":"retail-year",
            "previousPeriodCalendarType":"retail-year",
            "hour":"00:00+-+23:00",
            "separationType":"businessDays",
            "download":"true"
        }
    )

    download([endpoint], savepath)

if __name__ == "__main__":
    main()
