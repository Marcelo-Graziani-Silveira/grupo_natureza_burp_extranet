"""
Módulo para parsing de argumentos de linha de comando

Fornece funcionalidades padronizadas para:
- Parsing de datas (com valores padrão quando não informados)
- Validação de formatos
- Tratamento consistente entre diferentes bots
"""

import sys
from datetime import datetime, timedelta
from typing import TypedDict, NoReturn
from utils.logger import setup_logger

logger = setup_logger(__name__)


class DateParams(TypedDict):
    years: str
    startCurrentDate: str
    endCurrentDate: str
    startPreviousDate: str
    endPreviousDate: str


def log_usage_and_exit() -> NoReturn:
    logger.error("Uso correto: %s [start_date end_date]", sys.argv[0])
    logger.error("Datas devem estar no formato DD-MM-YYYY")
    sys.exit(1)


def parse_date_args(days_back: int = 7) -> DateParams:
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
        start_previous = (start_dt - timedelta(days=365)).strftime('%Y-%m-%d')
        end_previous = (end_dt - timedelta(days=365)).strftime('%Y-%m-%d')

        return {
            "years": str(datetime.now().year),
            "startCurrentDate": start_current,
            "endCurrentDate": end_current,
            "startPreviousDate": start_previous,
            "endPreviousDate": end_previous,
        }

    except ValueError as e:
        logger.error("Erro: Data inválida - %s", e)
        log_usage_and_exit()
