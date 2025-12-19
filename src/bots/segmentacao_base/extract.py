"""
Extrator de dados da Extranet Venda Direta Segmentação Base

Este script realiza a extração de dados de segmentação de base por PDV da extranet do Grupo Boticário.
Os dados são extraídos para ciclos específicos e salvos em arquivos Excel.

Modos de uso:
    Padrão (sem argumentos): Extrai dados do ciclo correspondente à data de ontem
    Com data específica: Extrai dados do ciclo correspondente à data informada
    Com ciclo específico: Extrai dados diretamente para o ciclo informado

Exemplos:
    python -m bots.segmentacao_base.extract  # Extrai dados do ciclo de ontem
    python -m bots.segmentacao_base.extract --dia 2025-08-25  # Extrai dados do ciclo correspondente a 25/08/2025
    python -m bots.segmentacao_base.extract --ciclo 202511  # Extrai dados diretamente do ciclo 202511

Parâmetros da requisição API (exemplo):
    "aggregation": "all",
    "years": "2025",
    "pillars": "Todos",
    "startCurrentCycle": "202511",
    "endCurrentCycle": "202511",
    "startPreviousCycle": "202411",
    "endPreviousCycle": "202411",
    "startCurrentDate": "2025-07-21",
    "endCurrentDate": "2025-08-10",
    "startPreviousDate": "2024-07-22",
    "endPreviousDate": "2024-08-11",
    # "pdvs": "22628",  # Comentado: filtro por PDV específico (não utilizado atualmente)
    "calendarType": "cycle",
    "previousPeriodCycleType": "retail-year",
    "previousPeriodCalendarType": "retail-year",
    "hour": "00:00 - 23:00",
    "separationType": "businessDays",
    "download": "true"
"""

import argparse
from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.ciclos import captacao_extendida, get_cycle_number, get_previous_cycle, yyyymmdd_to_dt, ciclos_dict, get_year_from_ciclo
from utils.logger import setup_logger
import sys

# Configuração do logger
logger = setup_logger(__name__)

def main():
    """
    Função principal que orquestra a extração de dados da extranet.

    Processa argumentos de linha de comando, determina os ciclos alvo
    e executa o download dos dados através da API.
    """
    # Parse dos argumentos de linha de comando
    parser = argparse.ArgumentParser(
        description='Extrator de dados de segmentação de base por PDV',
        epilog='Exemplos de uso:\n'
               '  python -m bots.segmentacao_base.extract\n'
               '  python -m bots.segmentacao_base.extract --dia 2025-08-25\n'
               '  python -m bots.segmentacao_base.extract --ciclo 202511',
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument('--dia', type=str, help='Data em formato YYYY-MM-DD')
    parser.add_argument('--ciclo', type=str, help='Ciclo em formato YYYYXX (ex: 202511)')

    args = parser.parse_args()

    # Filtro de PDVs comentado - caso precise filtrar por PDVs específicos no futuro, descomente as linhas abaixo
    # pdvs = ['20022', '22628']

    # Log do início do processo
    logger.info("Iniciando extração de dados de segmentação de base")

    # Determina a fonte dos ciclos com base nos argumentos
    if args.dia:
        logger.info(f"Modo de operação: data específica ({args.dia})")
        ciclos = captacao_extendida(yyyymmdd_to_dt(args.dia))
        logger.info(f"Ciclos identificados para a data: {ciclos}")
    elif args.ciclo:
        logger.info(f"Modo de operação: ciclo específico ({args.ciclo})")
        ciclos = [args.ciclo]
        logger.info(f"Ciclo selecionado: {ciclos}")
    else:
        # Padrão: ontem
        logger.info("Modo de operação: padrão (data de ontem)")
        ciclos = captacao_extendida()
        logger.info(f"Ciclos identificados para ontem: {ciclos}")

    # Verifica se há ciclos válidos
    if not ciclos:
        logger.error("Nenhum ciclo válido encontrado. Verifique os parâmetros informados.")
        sys.exit(1)

    # Prepara os endpoints para download
    logger.info(f"Preparando {len(ciclos)} endpoint(s) para download")

    endpoints = []

    for ciclo in ciclos:
        logger.info(f"Configurando endpoint para o ciclo {ciclo}")
        
        # Código comentado: filtro por PDVs específicos (20022 e 22628)
        # Caso precise filtrar por PDVs específicos no futuro, descomente o bloco abaixo e comente o bloco ativo
        # for pdv in pdvs:
        #     logger.info(f"  Configurando endpoint para PDV: {pdv}")
        #     endpoints.append(
        #         Endpoint(
        #             label="segmentacao_base",
        #             filename=f"vd_segmentacao_base_{pdv}_{get_cycle_number(ciclo)}-{get_year_from_ciclo(ciclo)}.xlsx",
        #             route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-status",
        #             key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5",
        #             params={
        #                 "aggregation": "all",
        #                 "years": get_year_from_ciclo(ciclo),
        #                 "pillars": "Todos",
        #                 "startCurrentCycle": ciclo,
        #                 "endCurrentCycle": ciclo,
        #                 "startPreviousCycle": get_previous_cycle(ciclo),
        #                 "endPreviousCycle": get_previous_cycle(ciclo),
        #                 "startCurrentDate": ciclos_dict[ciclo]['ini'],
        #                 "endCurrentDate": ciclos_dict[ciclo]['fim'],
        #                 "startPreviousDate": ciclos_dict[get_previous_cycle(ciclo)]['ini'],
        #                 "endPreviousDate": ciclos_dict[get_previous_cycle(ciclo)]['fim'],
        #                 "pdvs": pdv,
        #                 "calendarType": "cycle",
        #                 "previousPeriodCycleType": "retail-year",
        #                 "previousPeriodCalendarType": "retail-year",
        #                 "hour": "00:00+-+23:00",
        #                 "separationType": "businessDays",
        #                 "download": "true"
        #             }
        #         )
        #     )
        
        # Versão ativa: sem filtro de PDV (retorna dados de todos os PDVs)
        endpoints.append(
            Endpoint(
                label="segmentacao_base",
                filename=f"vd_segmentacao_base_{get_cycle_number(ciclo)}-{get_year_from_ciclo(ciclo)}.xlsx",
                route="https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-status",
                key="8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5",
                params={
                    "aggregation": "all",
                    "years": get_year_from_ciclo(ciclo),
                    "pillars": "Todos",
                    "startCurrentCycle": ciclo,
                    "endCurrentCycle": ciclo,
                    "startPreviousCycle": get_previous_cycle(ciclo),
                    "endPreviousCycle": get_previous_cycle(ciclo),
                    "startCurrentDate": ciclos_dict[ciclo]['ini'],
                    "endCurrentDate": ciclos_dict[ciclo]['fim'],
                    "startPreviousDate": ciclos_dict[get_previous_cycle(ciclo)]['ini'],
                    "endPreviousDate": ciclos_dict[get_previous_cycle(ciclo)]['fim'],
                    # "pdvs": pdv,  # Comentado: parâmetro de filtro por PDV específico
                    "calendarType": "cycle",
                    "previousPeriodCycleType": "retail-year",
                    "previousPeriodCalendarType": "retail-year",
                    "hour": "00:00+-+23:00",
                    "separationType": "businessDays",
                    "download": "true"
                }
            )
        )

    # Executa o download
    logger.info("Iniciando processo de download")
    try:
        download(endpoints)
        logger.info("Download concluído com sucesso")
    except Exception as e:
        logger.error(f"Erro durante o download: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
