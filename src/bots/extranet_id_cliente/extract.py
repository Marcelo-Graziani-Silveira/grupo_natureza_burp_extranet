"""
Extrator de dados do Indicador ID Cliente da Extranet

Como usar:
    python -m bots.extranet_id_cliente.extract [start_date end_date]

Exemplos:
    python -m bots.extranet_id_cliente.extract # extrai d-3 até d-1
    python -m bots.extranet_id_cliente.extract 2025-11-06 2025-11-08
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
        description='Extrator de dados do Indicador ID Cliente',
        epilog='Exemplos de uso:\n'
               '  python -m bots.extranet_id_cliente.extract # start_date = 1º do mês, end_date = d-1\n'
               '  python -m bots.extranet_id_cliente.extract 2025-11-01 2025-11-30\n',
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        'start_date',
        nargs='?',
        help='Data de início no formato YYYY-MM-DD (padrão: primeiro dia do mês atual)'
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
    
    # d-3 até d-1 (3 dias anteriores)
    start_date = (today - timedelta(days=3)).strftime('%Y-%m-%d')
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

def compute_dates(start_date_str, end_date_str):
    """Compute all required dates for the endpoint parameters."""
    start_current = datetime.strptime(start_date_str, '%Y-%m-%d')
    end_current = datetime.strptime(end_date_str, '%Y-%m-%d')

    # Calculate previous year dates (exactly 365 days prior)
    start_previous = (start_current - timedelta(days=365)).strftime('%Y-%m-%d')
    end_previous = (end_current - timedelta(days=365)).strftime('%Y-%m-%d')

    return {
        'startCurrentDate': start_date_str,
        'endCurrentDate': end_date_str,
        'startPreviousDate': start_previous,
        'endPreviousDate': end_previous,
        'years': end_current.strftime('%Y'),
        'month': end_current.strftime('%m')
    }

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

    dates = compute_dates(start_date_str, end_date_str)

    logger.info("Iniciando extração de dados: extranet_id_cliente")

    # Headers customizados para ID Cliente
    custom_headers = {
        "Cp-Code": "10145",
        "Revenue-Type": "gross-revenue",
        "Dash-View-Name": "client-id",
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
        nome_arquivo = f"cliente_id_{data_formatada}.xlsx"
        
        endpoints.append(
            Endpoint(
                label="extranet_id_cliente",
                filename=nome_arquivo,
                route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/client-id-indicator",
                key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5",
                params={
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

    try:
        download(endpoints)
        logger.info("Download concluído com sucesso")
    except Exception as e:
        logger.error(f"Erro durante o download: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
