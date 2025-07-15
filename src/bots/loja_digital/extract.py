"""
Extrator de dados da Extranet Loja Digital
"""
from extranet.endpoints import Endpoint
from utils.path import setup_download_paths
from extranet.downloader import download
from utils.logger import setup_logger
logger = setup_logger(__name__)


def main():
    """Fluxo principal de extração de dados da Loja Digital"""

    # Configura os caminhos para armazenamento dos arquivos
    paths = setup_download_paths(
        subdirname='extranet_loja_digital',  # Pasta base para os arquivos
        extradirs=[  # Subdiretórios adicionais
            'rawdata_hist',    # Para dados históricos brutos
            'tratado_hist',   # Para dados históricos processados
        ]
    )
    savepath = paths['rawdata']  # Diretório para os downloads atuais

    # Configuração do endpoint para extração de indicadores de performance
    endpoint = Endpoint(
        label="loja_digital",  # Nome identificador
        route="performance-indicators",  # Rota da API
        params={  # Parâmetros da consulta
            "aggregation": "pdv",
            "orderBy": "customerReferred",
            "order": "DESC",
            "numPage": "1",
            "numRows": "7",
            "years": "2025",
            "pillars": "Todos",
            "startCurrentDate": "2025-07-01",
            "endCurrentDate": "2025-07-07",
            "startPreviousDate": "2024-07-02",
            "endPreviousDate": "2024-07-07",
            "calendarType": "calendar",
            "previousPeriodCycleType": "retail-year",
            "previousPeriodCalendarType": "retail-year",
            "hour": "00:00+-+23:00",
            "separationType": "businessDays",
            "download": "true"  # Flag para download direto
        }
    )

    # Executa o processo de download
    download([endpoint], savepath)

if __name__ == "__main__":
    main()
