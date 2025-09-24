"""
Extrator de dados da Extranet Loja Digital

Como usar:
    python -m bots.loja_digital.extract [start_date end_date]

Exemplos:
    python -m bots.loja_digital.extract # start_date = d-3, end_date = d-1  
    python -m bots.loja_digital.extract 2025-08-01 2025-08-31

Parâmetros da requisição API:
    aggregation: pdv
    orderBy: customerReferred
    order: DESC
    leadOrigins: ["ACTIVE"] ou ["RECEPTIVE"]
    calendarType: calendar
    separationType: businessDays
    download: true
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
        description='Extrator de dados da Loja Digital',
        epilog='Exemplos de uso:\n'
               '  python -m bots.loja_digital.extract # start_date = d-3, end_date = d-1\n'
               '  python -m bots.loja_digital.extract 2025-08-01 2025-08-31\n',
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
    # Obtém a data atual
    hoje = datetime.today()

    # Define as datas conforme o requisito (3 dias de dados)
    data_inicial = (hoje - timedelta(days=3)).strftime('%Y-%m-%d')
    data_final = (hoje - timedelta(days=1)).strftime('%Y-%m-%d')
    
    return data_inicial, data_final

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

    logger.info("Iniciando extração de dados: loja_digital")

    # Lista para armazenar todos os endpoints (por dia e origem(ACTIVE e RECEPTIVE))
    endpoints = []
    
    # Gerar lista de datas do período (d-3 até d-1)
    start_date = datetime.strptime(dates['startCurrentDate'], '%Y-%m-%d')
    end_date = datetime.strptime(dates['endCurrentDate'], '%Y-%m-%d')
    
    # Gerar todas as datas do período
    current_date = start_date
    while current_date <= end_date:
        data_str = current_date.strftime('%Y-%m-%d')
        data_formatada = current_date.strftime('%d-%m-%Y')
        
        # Calcular data anterior (mesmo dia do ano passado)
        data_anterior = current_date - timedelta(days=365)
        data_anterior_str = data_anterior.strftime('%Y-%m-%d')
        
        logger.info(f"Configurando endpoints para data: {data_formatada}")
        
        # Processar ambas as origens para cada dia: ACTIVE e RECEPTIVE
        for origem in ['ACTIVE', 'RECEPTIVE']:
            logger.info(f"  Configurando endpoint para origem: {origem}")
            
            # Nome do arquivo seguindo o padrão: lj_digital_origem_data.xlsx
            nome_arquivo = f"lj_digital_{origem.lower()}_{data_formatada}.xlsx"
            
            # Configuração do endpoint para cada dia e origem
            endpoints.append(
                Endpoint(
                    label="extranet_loja_digital",
                    filename=nome_arquivo,
                    route="https://gi-lojadigital.prd.franqueado.grupoboticario.digital/performance-indicators",
                    key="sAO3i5LOxf8qQ4BfPcmf6COSTGSnUIR1k8dpskQ7",
                    params={
                        "aggregation": "pdv",
                        "orderBy": "customerReferred",
                        "order": "DESC",
                        "numPage": "1",
                        "numRows": "7",
                        "years": current_date.strftime('%Y'),
                        "pillars": "Todos",
                        "startCurrentDate": data_str,          # Mesmo dia para início e fim
                        "endCurrentDate": data_str,            # Mesmo dia para início e fim
                        "startPreviousDate": data_anterior_str, # Mesmo dia do ano anterior
                        "endPreviousDate": data_anterior_str,   # Mesmo dia do ano anterior
                        "calendarType": "calendar",
                        "previousPeriodCycleType": "retail-year",
                        "previousPeriodCalendarType": "retail-year",
                        "hour": "00:00+-+23:00",
                        "separationType": "businessDays",
                        "download": "true",
                        "leadOrigins": [origem],  # Origem específica para cada requisição
                    },
                    # Usa o método padrão: lambda json_obj: json_obj['data']
                )
            )
        
        # Próximo dia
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