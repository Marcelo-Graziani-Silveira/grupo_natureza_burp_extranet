"""
Extrator de dados do Programa de Fidelidade da Extranet

Como usar:
    python -m bots.extranet_fidelidade.extract [start_date end_date]

Exemplos:
    python -m bots.extranet_fidelidade.extract # extrai d-1 para d-1
    python -m bots.extranet_fidelidade.extract 2025-11-03 2025-11-03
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
        description='Extrator de dados do Programa de Fidelidade',
        epilog='Exemplos de uso:\n'
               '  python -m bots.extranet_fidelidade.extract # extrai d-1 para d-1\n'
               '  python -m bots.extranet_fidelidade.extract 2025-11-03 2025-11-03\n',
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        'start_date',
        nargs='?',
        help='Data de início no formato YYYY-MM-DD (padrão: ontem)'
    )
    parser.add_argument(
        'end_date',
        nargs='?',
        help='Data de fim no formato YYYY-MM-DD (padrão: ontem)'
    )
    return parser.parse_args()

def get_default_dates():
    """Return default dates (d-1 para d-1) as strings."""
    hoje = datetime.today()
    data_final = (hoje - timedelta(days=1)).strftime('%Y-%m-%d')
    return data_final, data_final

def validate_date(date_str):
    """Validate if a string is a valid date in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

def validate_date_range(start_date_str, end_date_str):
    """Validate that start_date == end_date (apenas um dia por execução)."""
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
    if start_date != end_date:
        raise ValueError("start_date e end_date devem ser iguais (extrai um dia por vez)")
    return True

def compute_dates(start_date_str, end_date_str):
    """Compute all required dates for the endpoint parameters."""
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
    
    # Data anterior (365 dias)
    start_previous = (start_date - timedelta(days=365)).strftime('%Y-%m-%d')
    end_previous = (end_date - timedelta(days=365)).strftime('%Y-%m-%d')

    return {
        'startCurrentDate': start_date_str,
        'endCurrentDate': end_date_str,
        'startPreviousDate': start_previous,
        'endPreviousDate': end_previous,
        'years': end_date.strftime('%Y'),
        'month': end_date.strftime('%m')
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

        # Validate that start_date == end_date (apenas um dia por execução)
        if not validate_date_range(args.start_date, args.end_date):
            logger.error("start_date e end_date devem ser iguais (extrai um dia por vez)")
            sys.exit(1)

        end_date_str = args.end_date
    else:
        _, end_date_str = get_default_dates()

    logger.info("Iniciando extração de dados: Programa Fidelidade")

    # Gerar endpoints para os últimos 3 dias (d, d-1, d-2)
    endpoints = []
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
    
    for dias_atras in range(3):
        data_atual = (end_date - timedelta(days=dias_atras))
        data_str = data_atual.strftime('%Y-%m-%d')
        data_formatada = data_atual.strftime('%d-%m-%Y')
        
        # Data anterior (365 dias + 1 dia)
        data_anterior = (data_atual - timedelta(days=364))
        data_anterior_str = data_anterior.strftime('%Y-%m-%d')
        data_anterior_formatada = data_anterior.strftime('%d-%m-%Y')
        
        logger.info(f"Configurando endpoint para: {data_formatada}")
        
        # Nome do arquivo em formato DD-MM-YYYY
        nome_arquivo = f"fidelidade_{data_formatada}.xlsx"
        
        endpoints.append(
            Endpoint(
                label="extranet_fidelidade",
                filename=nome_arquivo,
                route="https://clube-fidelidade.prd.franqueado.grupoboticario.digital/coupon-with-redemption",
                key="bA2nuhyaij52oXw1fgOk31PDIOJymQj99LHJriIw",
                params={
                    "aggregation": "cp",
                    "order": "DESC",
                    "years": data_atual.strftime('%Y'),
                    "pillars": "Todos",
                    "startCurrentDate": data_str,
                    "endCurrentDate": data_str,
                    "startPreviousDate": data_anterior_str,
                    "endPreviousDate": data_anterior_str,
                    "calendarType": "calendar",
                    "previousPeriodCycleType": "retail-year",
                    "previousPeriodCalendarType": "retail-year",
                    "hour": "00:00+-+23:00",
                    "separationType": "businessDays",
                    "transfers": "no-transfers",
                    "download": "true",
                }
            )
        )

    logger.info(f"Configurados {len(endpoints)} endpoints para download")

    try:
        download(endpoints)
        logger.info("Download concluído com sucesso")
    except Exception as e:
        logger.error(f"Erro durante o download: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()