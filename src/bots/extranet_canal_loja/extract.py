"""
Extrator de dados da Loja Extranet

Como usar:
    python -m bots.extranet_loja.extract [start_date end_date]

Exemplos:
    python -m bots.extranet_loja.extract # extrai d-3 até d-1
    python -m bots.extranet_loja.extract 2025-11-06 2025-11-08
"""

import sys
import argparse
from datetime import datetime, timedelta
from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.logger import setup_logger

logger = setup_logger(__name__)

def parse_args():
    """Parse command-line arguments for start and end dates."""
    parser = argparse.ArgumentParser(
        description='Extrator de dados da Loja',
        epilog='Exemplos de uso:\n'
               '  python -m bots.extranet_loja.extract # extrai d-3 até d-1\n'
               '  python -m bots.extranet_loja.extract 2025-11-06 2025-11-08\n',
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        'start_date',
        nargs='?',
        help='Data de início no formato YYYY-MM-DD (padrão: 3 dias atrás)'
    )
    parser.add_argument(
        'end_date',
        nargs='?',
        help='Data de fim no formato YYYY-MM-DD (padrão: ontem)'
    )
    return parser.parse_args()

def get_default_dates():
    """Return default start (d-3) and end (d-1) dates as strings."""
    today = datetime.now()
    
    # d-3 até d-1
    start_date = (today - timedelta(days=1)).strftime('%Y-%m-%d')
    end_date = (today - timedelta(days=1)).strftime('%Y-%m-%d')
    
    return start_date, end_date

def validate_date(date_str):
    """Validate if a string is a valid date in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

def validate_date_range(start_date_str, end_date_str):
    """Validate that start_date <= end_date."""
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
    return start_date <= end_date

def main():
    args = parse_args()

    # Set dates from arguments or defaults
    if args.start_date and args.end_date:
        if not validate_date(args.start_date):
            logger.error("Data de início inválida. Use o formato YYYY-MM-DD.")
            sys.exit(1)
        if not validate_date(args.end_date):
            logger.error("Data de fim inválida. Use o formato YYYY-MM-DD.")
            sys.exit(1)

        # Validate that start_date <= end_date
        if not validate_date_range(args.start_date, args.end_date):
            logger.error("Data de início deve ser anterior ou igual à data de fim.")
            sys.exit(1)

        start_date_str = args.start_date
        end_date_str = args.end_date
    else:
        start_date_str, end_date_str = get_default_dates()

    logger.info("Iniciando extração de dados: extranet_loja")

    # Headers customizados para Loja
    custom_headers = {
        "Revenue-Type": "gmv-revenue",
        "Cp-Code": "10145",
        "Dash-View-Name": "store-view/general",
        "channels": "LOJ",
    }

    # Gerar endpoints para cada dia do período
    endpoints = []
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
    
    current_date = start_date
    while current_date <= end_date:
        data_str = current_date.strftime('%Y-%m-%d')
        data_formatada = current_date.strftime('%d-%m-%Y')
        
        # Data anterior (364 dias - ano anterior varejo com +1 dia)
        data_anterior = (current_date - timedelta(days=364)).strftime('%Y-%m-%d')
        
        logger.info(f"Configurando endpoint para data: {data_formatada}")
        
        # Nome do arquivo em formato DD-MM-YYYY
        nome_arquivo = f"indicadores_lj_{data_formatada}.xlsx"
        
        endpoints.append(
            Endpoint(
                label="extranet_loja",
                filename=nome_arquivo,
                route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/store-indicators",
                key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5",
                params={
                    "orderBy": "revenueVariationPercentage",
                    "aggregation": "pdv",
                    "order": "DESC",
                    "years": current_date.strftime('%Y'),
                    "pillars": "Todos",
                    "startCurrentDate": data_str,
                    "endCurrentDate": data_str,
                    "startPreviousDate": data_anterior,
                    "endPreviousDate": data_anterior,
                    "calendarType": "calendar",
                    "previousPeriodCycleType": "retail-year",
                    "previousPeriodCalendarType": "retail-year",
                    "hour": "00:00+-+23:00",
                    "separationType": "businessDays",
                    "transfers": "no-transfers",
                    "channels": "LOJ",
                    "download": "true",
                },
                custom_headers=custom_headers,
                json_get_method=lambda json_obj: json_obj['data'],
            )
        )
        
        current_date += timedelta(days=1)
    
    logger.info(f"Configurados {len(endpoints)} endpoints para download")

    logger.info(f"Total de endpoints a processar: {len(endpoints)}")
    
    # Log detalhado de cada endpoint
    for i, ep in enumerate(endpoints, 1):
        logger.info(f"Endpoint {i}: {ep.filename}")
        logger.info(f"  Route: {ep.route}")
        logger.info(f"  Params: {ep.params}")
    
    try:
        download(endpoints)
        logger.info("Download concluído com sucesso")
    except Exception as e:
        logger.error(f"Erro durante o download: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
