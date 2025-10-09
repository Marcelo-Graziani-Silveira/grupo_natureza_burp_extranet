"""
Extrator de dados da Extranet | Gestão de resultados | Gestão Integrada | Treinamentos

Como usar:
    python -m bots.treinamentos.extract [conclusion_date]

Exemplos:
    python -m bots.treinamentos.extract # conclusion_date = d-1 (ontem)
    python -m bots.treinamentos.extract 2025-10-08

Parâmetros da requisição API:
    years: ano da data de conclusão
    pillars: Todos
    startCurrentDate: data de conclusão
    endCurrentDate: data de conclusão (mesma data)
    startPreviousDate: data do ano anterior
    endPreviousDate: data do ano anterior (mesma data)
    calendarType: calendar
    previousPeriodCalendarType: custom
    separationType: businessDays
    hour: 00:00+-+23:00
"""

import sys
import argparse
from datetime import datetime, timedelta
from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.logger import setup_logger

logger = setup_logger(__name__)

def parse_args():
    """Parse command-line arguments for conclusion date."""
    parser = argparse.ArgumentParser(
        description='Extrator de dados da treinamentos',
        epilog='Exemplos de uso:\n'
               '  python -m bots.treinamentos.extract # conclusion_date = d-1 (ontem)\n'
               '  python -m bots.treinamentos.extract 2025-10-08\n',
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        'conclusion_date',
        nargs='?',
        help='Data de conclusão no formato YYYY-MM-DD (padrão: ontem)'
    )
    return parser.parse_args()

def get_default_date():
    """Return default conclusion date (d-1) as string."""
    # Obtém a data atual
    hoje = datetime.today()

    # Define a data de conclusão como ontem (padrão do sistema)
    data_conclusao = (hoje - timedelta(days=1)).strftime('%Y-%m-%d')
    
    return data_conclusao

def validate_date(date_str):
    """Validate if a string is a valid date in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def compute_dates(conclusion_date_str):
    """Compute all required dates for the endpoint parameters."""
    conclusion_date = datetime.strptime(conclusion_date_str, '%Y-%m-%d')

    # Calculate previous year date (exactly 365 days prior)
    previous_date = (conclusion_date - timedelta(days=365)).strftime('%Y-%m-%d')

    return {
        'conclusionDate': conclusion_date_str,
        'previousDate': previous_date,
        'years': conclusion_date.strftime('%Y'),
        'month': conclusion_date.strftime('%m')
    }

def main():
    args = parse_args()

    # Set date from argument or default
    if args.conclusion_date:
        if not validate_date(args.conclusion_date):
            logger.error("Data de conclusão inválida. Use o formato YYYY-MM-DD.")
            sys.exit(1)
        conclusion_date_str = args.conclusion_date
    else:
        conclusion_date_str = get_default_date()

    dates = compute_dates(conclusion_date_str)

    logger.info("Iniciando extração de dados: treinamentos")

    # Lista para armazenar o endpoint
    endpoints = []
    
    # Usar a data de conclusão fornecida
    conclusion_date = datetime.strptime(dates['conclusionDate'], '%Y-%m-%d')
    data_formatada = conclusion_date.strftime('%d-%m-%Y')
    
    logger.info(f"Configurando endpoint para data de conclusão: {data_formatada}")
    
    # Nome do arquivo seguindo o padrão: treinamento_data.xlsx
    nome_arquivo = f"treinamento_{data_formatada}.xlsx"
    
    # Configuração do endpoint
    endpoints.append(
        Endpoint(
            label="extranet_treinamentos",
            filename=nome_arquivo,
            route="https://backend-core.prd.franqueado.grupoboticario.digital/export-file",
            key="Tm4EKwkniyqOeCnsxkfI4Av9Xj9YK9Q8saPexGM0",
            params={
                "years": dates['years'],
                "pillars": "Todos",
                "startCurrentDate": dates['conclusionDate'],     # Data de conclusão
                "endCurrentDate": dates['conclusionDate'],       # Mesma data (apenas conclusão)
                "startPreviousDate": dates['previousDate'],      # Data do ano anterior
                "endPreviousDate": dates['previousDate'],        # Mesma data do ano anterior
                "calendarType": "calendar",
                "previousPeriodCycleType": "retail-year",
                "previousPeriodCalendarType": "custom",
                "hour": "00:00+-+23:00",
                "separationType": "businessDays",
            },
            custom_headers={
                "Revenue-Type": "gross-revenue",
                "Cp-Code": "10145",
                "Dash-View-Name": "trainings/selling-force"
            },
            # Usa o método padrão: lambda json_obj: json_obj['data']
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