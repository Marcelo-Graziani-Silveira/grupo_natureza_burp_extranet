"""
Extrator de dados da Extranet Loja Digital

Como usar:
    python -m bots.omni_quality.extract [start_date end_date]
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
        description='Extrator de dados do Omni Qualidade E-commerce',
        epilog='Exemplos de uso:\n'
               '  python -m bots.omni_quality.extract # start_date = 1º do mês, end_date = d-1\n'
               '  python -m bots.omni_quality.extract 2025-08-01 2025-08-31\n',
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
    """Return default start (first day of current month) and end (d-1) dates as strings."""
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    
    # Primeiro dia do mês atual
    first_day_of_month = today.replace(day=1)
    
    return first_day_of_month.strftime('%Y-%m-%d'), yesterday.strftime('%Y-%m-%d')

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
        'years': end_current.strftime('%Y'),  # Use year from end_date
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

    logger.info("Iniciando extração de dados: omni_quality")

    # Configuração do endpoint
    endpoints = [
        Endpoint(
            label="omni_quality",
            filename=f"omni_qual_{dates['month']}-{dates['years']}.xlsx",
            route="https://omnichannel.prd.franqueado.grupoboticario.digital/omni-order-detail",
            key="ESFSTz8adu4OW3rPPjb6E8sML93vSeCi7LGfpFzr",
            params={
                "numPage": "1",
                "numRows": "7",
                "orderBy": "approvalDate",
                "order": "DESC",
                "years": dates['years'],
                "pillars": "Todos",
                "startCurrentDate": dates['startCurrentDate'],
                "endCurrentDate": dates['endCurrentDate'],
                "startPreviousDate": dates['startPreviousDate'],
                "endPreviousDate": dates['endPreviousDate'],
                "calendarType": "calendar",
                "previousPeriodCycleType": "retail-year",
                "previousPeriodCalendarType": "retail-year",
                "hour": "00:00+-+23:00",
                "separationType": "businessDays",
                "download": "true",
            },
            json_get_method = lambda json_obj: json_obj['data']['downloadUrl'],
        ),
    ]

    try:
        download(endpoints)
    except Exception as e:
        logger.error(f"Erro durante o download: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
