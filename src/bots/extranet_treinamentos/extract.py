"""
Extrator de dados da Extranet | Gestão de resultados | Gestão Integrada | Treinamentos

Como usar:
    python -m bots.extranet_treinamentos.extract [conclusion_date]

Exemplos:
    python -m bots.extranet_treinamentos.extract # conclusion_date = d-1 (ontem)
    python -m bots.extranet_treinamentos.extract 2025-12-07

Parâmetros da requisição API:
    years: ano da data de conclusão
    pillars: Todos
    startCurrentDate: data de conclusão
    endCurrentDate: data de conclusão (mesma data)
    startPreviousDate: data do ano anterior - 5 dias (365 dias antes - 5 dias)
    endPreviousDate: data do ano anterior + 1 dia (365 dias antes + 1 dia)
    partial: YEAR_TO_DATE
    calendarType: calendar
    previousPeriodCycleType: retail-year
    previousPeriodCalendarType: week
    separationType: businessDays
    transfers: no-transfers
    hour: 00:00+-+21:00

Headers customizados:
    Revenue-Type: gross-revenue
    Cp-Code: 10145
    Dash-View-Name: trainings/selling-force

A resposta retorna um JSON com data[0].downloadUrl contendo a URL do arquivo Excel.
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

    # Calculate previous period dates
    # Baseado no frontend: P. ANTERIOR mostra 7 dias antes da data atual (mesmo ano)
    # Exemplo: 30/11/2025 -> 23/11/2025 - 23/11/2025
    # Nota: O frontend mostra o período anterior no mesmo ano, não no ano anterior
    previous_date = conclusion_date - timedelta(days=7)
    start_previous_date = previous_date.strftime('%Y-%m-%d')
    end_previous_date = previous_date.strftime('%Y-%m-%d')

    return {
        'conclusionDate': conclusion_date_str,
        'startPreviousDate': start_previous_date,
        'endPreviousDate': end_previous_date,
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
    logger.info(f"Parâmetros da requisição:")
    logger.info(f"  startCurrentDate: {dates['conclusionDate']}")
    logger.info(f"  endCurrentDate: {dates['conclusionDate']}")
    logger.info(f"  startPreviousDate: {dates['startPreviousDate']}")
    logger.info(f"  endPreviousDate: {dates['endPreviousDate']}")
    
    # Nome do arquivo seguindo o padrão: treinamento_data.xlsx
    nome_arquivo_pessoa = f"treinamento_pessoa_{data_formatada}.xlsx"
    nome_arquivo_pdv = f"treinamento_pdv_{data_formatada}.xlsx"
    
    # Parâmetros comuns para ambos os endpoints
    params_comuns = {
        "years": dates['years'],
        "pillars": "Todos",
        "startCurrentDate": dates['conclusionDate'],     # Data de conclusão
        "endCurrentDate": dates['conclusionDate'],         # Mesma data (apenas conclusão)
        "startPreviousDate": dates['startPreviousDate'],  # Data do ano anterior - 5 dias
        "endPreviousDate": dates['endPreviousDate'],      # Data do ano anterior + 1 dia
        "partial": "YEAR_TO_DATE",
        "calendarType": "calendar",
        "previousPeriodCycleType": "retail-year",
        "previousPeriodCalendarType": "week",  # Corrigido: Burp mostra "week"
        "hour": "00:00+-+21:00",  # Corrigido: Burp mostra "00:00+-+21:00"
        "separationType": "businessDays",
        "transfers": "no-transfers",
    }
    
    headers_comuns = {
        "Revenue-Type": "gross-revenue",  # Corrigido: Burp mostra "gross-revenue" para gerar novo arquivo
        "Cp-Code": "10145",
        "Dash-View-Name": "trainings/selling-force"
    }
    
    # Função para selecionar arquivo baseado no nome e filtros (usando closure para capturar params_comuns)
    def criar_seletor_pessoa(params_esperados):
        """Cria função seletora para arquivo 'Pessoa' que corresponde aos filtros solicitados"""
        def selecionar(json_obj):
            data_list = json_obj.get('data', [])
            logger.debug(f"Selecionando arquivo 'Pessoa' de {len(data_list)} arquivos disponíveis")
            logger.debug(f"Data esperada: {params_esperados.get('startCurrentDate')} a {params_esperados.get('endCurrentDate')}")
            
            # Primeiro: tentar encontrar arquivo que corresponde exatamente aos filtros
            for item in data_list:
                if 'Pessoa' in item.get('fileName', ''):
                    filters = item.get('filters', {})
                    file_start = filters.get('startCurrentDate')
                    file_end = filters.get('endCurrentDate')
                    logger.debug(f"Arquivo 'Pessoa' encontrado: {item.get('fileName')} - Filtros: {file_start} a {file_end}")
                    if (file_start == params_esperados.get('startCurrentDate') and
                        file_end == params_esperados.get('endCurrentDate')):
                        logger.info(f"✓ Arquivo 'Pessoa' selecionado com filtros correspondentes: {item.get('fileName')}")
                        return item['downloadUrl']
            
            # Fallback: primeiro arquivo com "Pessoa" no nome
            for item in data_list:
                if 'Pessoa' in item.get('fileName', ''):
                    filters = item.get('filters', {})
                    logger.warning(f"⚠ Usando arquivo 'Pessoa' com filtros diferentes: {item.get('fileName')} - {filters.get('startCurrentDate')} a {filters.get('endCurrentDate')}")
                    return item['downloadUrl']
            
            # Último fallback: primeiro arquivo da lista
            if data_list:
                logger.warning(f"⚠ Nenhum arquivo 'Pessoa' encontrado, usando primeiro da lista: {data_list[0].get('fileName')}")
                return data_list[0]['downloadUrl']
            return None
        return selecionar
    
    def criar_seletor_pdv(params_esperados):
        """Cria função seletora para arquivo 'PDV' que corresponde aos filtros solicitados"""
        def selecionar(json_obj):
            data_list = json_obj.get('data', [])
            logger.debug(f"Selecionando arquivo 'PDV' de {len(data_list)} arquivos disponíveis")
            logger.debug(f"Data esperada: {params_esperados.get('startCurrentDate')} a {params_esperados.get('endCurrentDate')}")
            
            # Primeiro: tentar encontrar arquivo que corresponde exatamente aos filtros
            for item in data_list:
                if 'PDV' in item.get('fileName', ''):
                    filters = item.get('filters', {})
                    file_start = filters.get('startCurrentDate')
                    file_end = filters.get('endCurrentDate')
                    logger.debug(f"Arquivo 'PDV' encontrado: {item.get('fileName')} - Filtros: {file_start} a {file_end}")
                    if (file_start == params_esperados.get('startCurrentDate') and
                        file_end == params_esperados.get('endCurrentDate')):
                        logger.info(f"✓ Arquivo 'PDV' selecionado com filtros correspondentes: {item.get('fileName')}")
                        return item['downloadUrl']
            
            # Fallback: primeiro arquivo com "PDV" no nome
            for item in data_list:
                if 'PDV' in item.get('fileName', ''):
                    filters = item.get('filters', {})
                    logger.warning(f"⚠ Usando arquivo 'PDV' com filtros diferentes: {item.get('fileName')} - {filters.get('startCurrentDate')} a {filters.get('endCurrentDate')}")
                    return item['downloadUrl']
            
            # Último fallback: último arquivo da lista ou primeiro
            if data_list:
                logger.warning(f"⚠ Nenhum arquivo 'PDV' encontrado, usando {'último' if len(data_list) > 1 else 'primeiro'} da lista: {data_list[-1 if len(data_list) > 1 else 0].get('fileName')}")
                return data_list[-1]['downloadUrl'] if len(data_list) > 1 else data_list[0]['downloadUrl']
            return None
        return selecionar
    
    # Endpoint 1: Visão Geral Treinamento Pessoa
    endpoints.append(
        Endpoint(
            label="extranet_treinamentos_pessoa",
            filename=nome_arquivo_pessoa,
            route="https://backend-core.prd.franqueado.grupoboticario.digital/export-file",
            key="Tm4EKwkniyqOeCnsxkfI4Av9Xj9YK9Q8saPexGM0",
            params=params_comuns.copy(),
            custom_headers=headers_comuns.copy(),
            method='POST',
            json_body={
                "url": "https://trainings.prd.franqueado.grupoboticario.digital/training-adhesion-details",  # Corrigido: Burp mostra "training-adhesion-details"
                "apiKey": "wwxm3tMlJr5KHtqiIhC765BDoAB9wjv99hJyyQU4",
                "fileType": "xlsx"
            },
            # Extrai a URL de download do arquivo que contém "Pessoa" no nome e corresponde aos filtros
            json_get_method=criar_seletor_pessoa(params_comuns),
        )
    )
    
    # Endpoint 2: Visão Geral Treinamento PDV
    endpoints.append(
        Endpoint(
            label="extranet_treinamentos_pdv",
            filename=nome_arquivo_pdv,
            route="https://backend-core.prd.franqueado.grupoboticario.digital/export-file",
            key="Tm4EKwkniyqOeCnsxkfI4Av9Xj9YK9Q8saPexGM0",
            params=params_comuns.copy(),
            custom_headers=headers_comuns.copy(),
            method='POST',
            json_body={
                "url": "https://trainings.prd.franqueado.grupoboticario.digital/unit-list",
                "apiKey": "wwxm3tMlJr5KHtqiIhC765BDoAB9wjv99hJyyQU4",
                "fileType": "xlsx"
            },
            # Extrai a URL de download do arquivo que contém "PDV" no nome e corresponde aos filtros
            json_get_method=criar_seletor_pdv(params_comuns),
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