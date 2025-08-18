"""
Módulo para parsing de argumentos de linha de comando

Fornece funcionalidades padronizadas para:
- Parsing de datas (com valores padrão quando não informados)
- Validação de formatos
- Tratamento consistente entre diferentes bots
"""

import sys
from datetime import datetime, timedelta
from typing import TypedDict, NoReturn, Dict
from utils.logger import setup_logger
from utils.ciclos import get_ciclo

logger = setup_logger(__name__)


class DateParams(TypedDict):
    startCurrentDate: str
    endCurrentDate: str


def log_usage_and_exit() -> NoReturn:
    logger.error("Uso correto: %s [start_date end_date]", sys.argv[0])
    logger.error("Datas devem estar no formato DD-MM-YYYY")
    sys.exit(1)


def parse_dates_start_end(days_back: int = 7) -> DateParams:
    """
    Parseia argumentos de data da linha de comando com fallback para valores padrão.

    Args:
        days_back: Número de dias para retroceder quando nenhum argumento é informado.

    Returns:
        DateParams: Dicionário com datas atuais e correspondentes do ano anterior.

    Raises:
        ValueError: Se as datas forem inválidas ou estiverem em formato incorreto.
    """
    # Verifica se foram passados zero ou dois argumentos (além do nome do script)
    if len(sys.argv) not in [1, 3]:
        log_usage_and_exit()

    try:
        # Se datas forem fornecidas via linha de comando
        if len(sys.argv) == 3:
            # Converte de DD-MM-YYYY para datetime
            start_dt = datetime.strptime(sys.argv[1], '%d-%m-%Y')
            end_dt = datetime.strptime(sys.argv[2], '%d-%m-%Y')
        else:
            # Usa intervalo padrão
            end_dt = datetime.now()
            start_dt = end_dt - timedelta(days=days_back)

        # Converte datas para formato ISO (YYYY-MM-DD)
        start_current = start_dt.strftime('%Y-%m-%d')
        end_current = end_dt.strftime('%Y-%m-%d')

        return {
            "startCurrentDate": start_current,
            "endCurrentDate": end_current,
        }

    except ValueError as e:
        logger.error("Erro: Data inválida - %s", e)
        log_usage_and_exit()


# date_str is in YYYY-MM-DD format
def get_year(date_str: str) -> str:
    return str(datetime.strptime(date_str, "%Y-%m-%d").year)


# date_str is in YYYY-MM-DD format
def subtract_one_in_year(date_str: str) -> str:
    dt = datetime.strptime(date_str, '%Y-%m-%d')
    return (dt - timedelta(days=365)).strftime('%Y-%m-%d')


def get_dates_from_argv() -> Dict[str, str]:
    dates = parse_dates_start_end()
    start_current_date = dates['startCurrentDate']
    end_current_date = dates['endCurrentDate']
    start_previous_date = subtract_one_in_year(start_current_date)
    end_previous_date = subtract_one_in_year(end_current_date)
    years = get_year(end_current_date)
    return {
        "startCurrentDate": start_current_date,
        "endCurrentDate": end_current_date,
        "startPreviousDate": start_previous_date,
        "endPreviousDate": end_previous_date,
        "years": years,
    }


def parse_ciclos(dates: Dict[str, str]) -> Dict[str, str]:
    return {
        "startCurrentCycle": get_ciclo(dates['startCurrentDate']),
        "endCurrentCycle": get_ciclo(dates['endCurrentDate']),
        "startPreviousCycle": get_ciclo(dates['startPreviousDate']),
        "endPreviousCycle": get_ciclo(dates['endPreviousDate']),
    }
