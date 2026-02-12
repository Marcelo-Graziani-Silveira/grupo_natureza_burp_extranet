"""
Extrator de dados do Indicador ID Cliente da Extranet
Versão: Preparada para Airflow (Parâmetros Dinâmicos)
"""

import sys
import argparse
from datetime import datetime, timedelta
from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.logger import setup_logger

logger = setup_logger(__name__)

def parse_args():
    parser = argparse.ArgumentParser(description='Extração retroativa ID Cliente', formatter_class=argparse.RawTextHelpFormatter)
    # Definindo argumentos nomeados para facilitar a chamada no Airflow (--start_date e --end_date)
    parser.add_argument('--start_date', type=str, help='Data de início no formato YYYY-MM-DD')
    parser.add_argument('--end_date', type=str, help='Data de fim no formato YYYY-MM-DD')
    return parser.parse_args()

def get_default_dates():
    today = datetime.now()
    # Padrão: D-3 até D-1
    start_date = (today - timedelta(days=3)).strftime('%Y-%m-%d')
    end_date = (today - timedelta(days=1)).strftime('%Y-%m-%d')
    return start_date, end_date

def main():
    args = parse_args()

    # Se os argumentos forem passados via CLI, usa eles. Senão, usa o default.
    if args.start_date and args.end_date:
        start_date_str = args.start_date
        end_date_str = args.end_date
        logger.info(f"Modo Retroativo Ativado: {start_date_str} até {end_date_str}")
    else:
        start_date_str, end_date_str = get_default_dates()
        logger.info(f"Modo Diário Ativado: {start_date_str} até {end_date_str}")

    custom_headers = {
        "cp-code": "10145",
        "dash-view-name": "client-id",
        "revenue-type": "gross-revenue",
        "referer": "https://extranet.grupoboticario.com.br/",
        "origin": "https://extranet.grupoboticario.com.br",
    }

    endpoints = []
    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
    except ValueError as e:
        logger.error(f"Formato de data inválido. Use YYYY-MM-DD: {e}")
        sys.exit(1)
    
    current_date = start_date
    while current_date <= end_date:
        data_str = current_date.strftime('%Y-%m-%d')
        data_formatada = current_date.strftime('%d-%m-%Y')
        # Ajuste para período anterior (Retail Year costuma ser 364 dias ou ciclo anterior)
        data_anterior = (current_date - timedelta(days=364)).strftime('%Y-%m-%d')
        
        nome_arquivo = f"cliente_id_{data_formatada}.xlsx"
        
        endpoints.append(
            Endpoint(
                label="extranet_id_cliente",
                filename=nome_arquivo,
                route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/client-id-indicator",
                params={
                    "years": current_date.strftime('%Y'),
                    "pillars": "Todos",
                    "startCurrentDate": data_str,
                    "endCurrentDate": data_str,
                    "startPreviousDate": data_anterior,
                    "endPreviousDate": data_anterior,
                    "partial": "YEAR_TO_DATE",
                    "calendarType": "calendar",
                    "previousPeriodCycleType": "retail-year",
                    "previousPeriodCalendarType": "retail-year",
                    "hour": "00:00+-+23:00",
                    "separationType": "businessDays",
                    "transfers": "no-transfers",
                    "download": "true"
                },
                custom_headers=custom_headers,
                json_get_method=lambda json_obj: json_obj['data'],
                key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5" 
            )
        )
        current_date += timedelta(days=1)
    
    if not endpoints:
        logger.warning("Nenhum endpoint configurado para o intervalo informado.")
        return

    try:
        download(endpoints)
        logger.info("Processo de extração concluído com sucesso")
    except Exception as e:
        logger.error(f"Falha no download: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()