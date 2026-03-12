from datetime import datetime, timedelta
from bisect import bisect_right
from typing import List

def yyyymmdd_to_dt(datestr: str):
    """'%Y-%m-%d' -> datetime"""
    return datetime.strptime(datestr, '%Y-%m-%d')

ciclos_dict = {
    '202301': {'ini': '2022-12-26', 'fim': '2023-01-22'},
    '202302': {'ini': '2023-01-23', 'fim': '2023-02-12'},
    '202303': {'ini': '2023-02-13', 'fim': '2023-03-05'},
    '202304': {'ini': '2023-03-06', 'fim': '2023-03-26'},
    '202305': {'ini': '2023-03-27', 'fim': '2023-04-16'},
    '202306': {'ini': '2023-04-17', 'fim': '2023-05-14'},
    '202307': {'ini': '2023-05-15', 'fim': '2023-05-28'},
    '202308': {'ini': '2023-05-29', 'fim': '2023-06-12'},
    '202309': {'ini': '2023-06-13', 'fim': '2023-07-02'},
    '202310': {'ini': '2023-07-03', 'fim': '2023-07-23'},
    '202311': {'ini': '2023-07-24', 'fim': '2023-08-13'},
    '202312': {'ini': '2023-08-14', 'fim': '2023-09-03'},
    '202313': {'ini': '2023-09-04', 'fim': '2023-09-24'},
    '202314': {'ini': '2023-09-25', 'fim': '2023-10-15'},
    '202315': {'ini': '2023-10-16', 'fim': '2023-10-29'},
    '202316': {'ini': '2023-10-30', 'fim': '2023-11-26'},
    '202317': {'ini': '2023-11-27', 'fim': '2023-12-25'},
    '202401': {'ini': '2023-12-26', 'fim': '2024-01-21'},
    '202402': {'ini': '2024-01-22', 'fim': '2024-02-11'},
    '202403': {'ini': '2024-02-12', 'fim': '2024-03-03'},
    '202404': {'ini': '2024-03-04', 'fim': '2024-03-24'},
    '202405': {'ini': '2024-03-25', 'fim': '2024-04-14'},
    '202406': {'ini': '2024-04-15', 'fim': '2024-05-12'},
    '202407': {'ini': '2024-05-13', 'fim': '2024-05-26'},
    '202408': {'ini': '2024-05-27', 'fim': '2024-06-12'},
    '202409': {'ini': '2024-06-13', 'fim': '2024-06-30'},
    '202410': {'ini': '2024-07-01', 'fim': '2024-07-21'},
    '202411': {'ini': '2024-07-22', 'fim': '2024-08-11'},
    '202412': {'ini': '2024-08-12', 'fim': '2024-09-01'},
    '202413': {'ini': '2024-09-02', 'fim': '2024-09-22'},
    '202414': {'ini': '2024-09-23', 'fim': '2024-10-13'},
    '202415': {'ini': '2024-10-14', 'fim': '2024-11-03'},
    '202416': {'ini': '2024-11-04', 'fim': '2024-12-01'},
    '202417': {'ini': '2024-12-02', 'fim': '2024-12-25'},
    '202501': {'ini': '2024-12-26', 'fim': '2025-01-19'},
    '202502': {'ini': '2025-01-20', 'fim': '2025-02-09'},
    '202503': {'ini': '2025-02-10', 'fim': '2025-03-02'},
    '202504': {'ini': '2025-03-03', 'fim': '2025-03-23'},
    '202505': {'ini': '2025-03-24', 'fim': '2025-04-13'},
    '202506': {'ini': '2025-04-14', 'fim': '2025-05-11'},
    '202507': {'ini': '2025-05-12', 'fim': '2025-05-25'},
    '202508': {'ini': '2025-05-26', 'fim': '2025-06-12'},
    '202509': {'ini': '2025-06-13', 'fim': '2025-06-29'},
    '202510': {'ini': '2025-06-30', 'fim': '2025-07-20'},
    '202511': {'ini': '2025-07-21', 'fim': '2025-08-10'},
    '202512': {'ini': '2025-08-11', 'fim': '2025-08-31'},
    '202513': {'ini': '2025-09-01', 'fim': '2025-09-21'},
    '202514': {'ini': '2025-09-22', 'fim': '2025-10-12'},
    '202515': {'ini': '2025-10-13', 'fim': '2025-11-02'},
    '202516': {'ini': '2025-11-03', 'fim': '2025-11-30'},
    '202517': {'ini': '2025-12-01', 'fim': '2025-12-25'},
    # Ciclos de 2026 adicionados
    '202601': {'ini': '2025-12-26', 'fim': '2026-01-19'},
    '202602': {'ini': '2026-01-20', 'fim': '2026-02-09'},
    '202603': {'ini': '2026-02-10', 'fim': '2026-03-02'},
    '202604': {'ini': '2026-03-03', 'fim': '2026-03-23'}, 
    '202605': {'ini': '2026-03-24', 'fim': '2026-04-13'},
    '202606': {'ini': '2026-04-14', 'fim': '2026-05-11'},
    '202607': {'ini': '2026-05-12', 'fim': '2026-05-25'},
    '202608': {'ini': '2026-05-26', 'fim': '2026-06-15'},
    '202609': {'ini': '2026-06-17', 'fim': '2026-06-29'},
    '202610': {'ini': '2026-06-30', 'fim': '2026-07-20'},
    '202611': {'ini': '2026-07-21', 'fim': '2026-08-10'},
    '202612': {'ini': '2026-08-11', 'fim': '2026-08-31'},
    '202613': {'ini': '2026-09-01', 'fim': '2026-09-21'},
    '202614': {'ini': '2026-09-22', 'fim': '2026-10-13'},
    '202615': {'ini': '2026-10-14', 'fim': '2026-11-02'},
    '202616': {'ini': '2026-11-03', 'fim': '2026-11-29'},
    '202617': {'ini': '2026-11-30', 'fim': '2026-12-25'},
}

ciclos_list = [
    ['202301', yyyymmdd_to_dt('2022-12-26'), yyyymmdd_to_dt('2023-01-22')],
    ['202302', yyyymmdd_to_dt('2023-01-23'), yyyymmdd_to_dt('2023-02-12')],
    ['202303', yyyymmdd_to_dt('2023-02-13'), yyyymmdd_to_dt('2023-03-05')],
    ['202304', yyyymmdd_to_dt('2023-03-06'), yyyymmdd_to_dt('2023-03-26')],
    ['202305', yyyymmdd_to_dt('2023-03-27'), yyyymmdd_to_dt('2023-04-16')],
    ['202306', yyyymmdd_to_dt('2023-04-17'), yyyymmdd_to_dt('2023-05-14')],
    ['202307', yyyymmdd_to_dt('2023-05-15'), yyyymmdd_to_dt('2023-05-28')],
    ['202308', yyyymmdd_to_dt('2023-05-29'), yyyymmdd_to_dt('2023-06-12')],
    ['202309', yyyymmdd_to_dt('2023-06-13'), yyyymmdd_to_dt('2023-07-02')],
    ['202310', yyyymmdd_to_dt('2023-07-03'), yyyymmdd_to_dt('2023-07-23')],
    ['202311', yyyymmdd_to_dt('2023-07-24'), yyyymmdd_to_dt('2023-08-13')],
    ['202312', yyyymmdd_to_dt('2023-08-14'), yyyymmdd_to_dt('2023-09-03')],
    ['202313', yyyymmdd_to_dt('2023-09-04'), yyyymmdd_to_dt('2023-09-24')],
    ['202314', yyyymmdd_to_dt('2023-09-25'), yyyymmdd_to_dt('2023-10-15')],
    ['202315', yyyymmdd_to_dt('2023-10-16'), yyyymmdd_to_dt('2023-10-29')],
    ['202316', yyyymmdd_to_dt('2023-10-30'), yyyymmdd_to_dt('2023-11-26')],
    ['202317', yyyymmdd_to_dt('2023-11-27'), yyyymmdd_to_dt('2023-12-25')],
    ['202401', yyyymmdd_to_dt('2023-12-26'), yyyymmdd_to_dt('2024-01-21')],
    ['202402', yyyymmdd_to_dt('2024-01-22'), yyyymmdd_to_dt('2024-02-11')],
    ['202403', yyyymmdd_to_dt('2024-02-12'), yyyymmdd_to_dt('2024-03-03')],
    ['202404', yyyymmdd_to_dt('2024-03-04'), yyyymmdd_to_dt('2024-03-24')],
    ['202405', yyyymmdd_to_dt('2024-03-25'), yyyymmdd_to_dt('2024-04-14')],
    ['202406', yyyymmdd_to_dt('2024-04-15'), yyyymmdd_to_dt('2024-05-12')],
    ['202407', yyyymmdd_to_dt('2024-05-13'), yyyymmdd_to_dt('2024-05-26')],
    ['202408', yyyymmdd_to_dt('2024-05-27'), yyyymmdd_to_dt('2024-06-12')],
    ['202409', yyyymmdd_to_dt('2024-06-13'), yyyymmdd_to_dt('2024-06-30')],
    ['202410', yyyymmdd_to_dt('2024-07-01'), yyyymmdd_to_dt('2024-07-21')],
    ['202411', yyyymmdd_to_dt('2024-07-22'), yyyymmdd_to_dt('2024-08-11')],
    ['202412', yyyymmdd_to_dt('2024-08-12'), yyyymmdd_to_dt('2024-09-01')],
    ['202413', yyyymmdd_to_dt('2024-09-02'), yyyymmdd_to_dt('2024-09-22')],
    ['202414', yyyymmdd_to_dt('2024-09-23'), yyyymmdd_to_dt('2024-10-13')],
    ['202415', yyyymmdd_to_dt('2024-10-14'), yyyymmdd_to_dt('2024-11-03')],
    ['202416', yyyymmdd_to_dt('2024-11-04'), yyyymmdd_to_dt('2024-12-01')],
    ['202417', yyyymmdd_to_dt('2024-12-02'), yyyymmdd_to_dt('2024-12-25')],
    ['202501', yyyymmdd_to_dt('2024-12-26'), yyyymmdd_to_dt('2025-01-19')],
    ['202502', yyyymmdd_to_dt('2025-01-20'), yyyymmdd_to_dt('2025-02-09')],
    ['202503', yyyymmdd_to_dt('2025-02-10'), yyyymmdd_to_dt('2025-03-02')],
    ['202504', yyyymmdd_to_dt('2025-03-03'), yyyymmdd_to_dt('2025-03-23')],
    ['202505', yyyymmdd_to_dt('2025-03-24'), yyyymmdd_to_dt('2025-04-13')],
    ['202506', yyyymmdd_to_dt('2025-04-14'), yyyymmdd_to_dt('2025-05-11')],
    ['202507', yyyymmdd_to_dt('2025-05-12'), yyyymmdd_to_dt('2025-05-25')],
    ['202508', yyyymmdd_to_dt('2025-05-26'), yyyymmdd_to_dt('2025-06-12')],
    ['202509', yyyymmdd_to_dt('2025-06-13'), yyyymmdd_to_dt('2025-06-29')],
    ['202510', yyyymmdd_to_dt('2025-06-30'), yyyymmdd_to_dt('2025-07-20')],
    ['202511', yyyymmdd_to_dt('2025-07-21'), yyyymmdd_to_dt('2025-08-10')],
    ['202512', yyyymmdd_to_dt('2025-08-11'), yyyymmdd_to_dt('2025-08-31')],
    ['202513', yyyymmdd_to_dt('2025-09-01'), yyyymmdd_to_dt('2025-09-21')],
    ['202514', yyyymmdd_to_dt('2025-09-22'), yyyymmdd_to_dt('2025-10-12')],
    ['202515', yyyymmdd_to_dt('2025-10-13'), yyyymmdd_to_dt('2025-11-02')],
    ['202516', yyyymmdd_to_dt('2025-11-03'), yyyymmdd_to_dt('2025-11-30')],
    ['202517', yyyymmdd_to_dt('2025-12-01'), yyyymmdd_to_dt('2025-12-25')],
    # Ciclos de 2026 adicionados
    ['202601', yyyymmdd_to_dt('2025-12-26'), yyyymmdd_to_dt('2026-01-19')],
    ['202602', yyyymmdd_to_dt('2026-01-20'), yyyymmdd_to_dt('2026-02-09')],
    ['202603', yyyymmdd_to_dt('2026-02-10'), yyyymmdd_to_dt('2026-03-02')],
    ['202604', yyyymmdd_to_dt('2026-03-03'), yyyymmdd_to_dt('2026-03-23')],
    ['202605', yyyymmdd_to_dt('2026-03-24'), yyyymmdd_to_dt('2026-04-13')],
    ['202606', yyyymmdd_to_dt('2026-04-14'), yyyymmdd_to_dt('2026-05-11')],
    ['202607', yyyymmdd_to_dt('2026-05-12'), yyyymmdd_to_dt('2026-05-25')],
    ['202608', yyyymmdd_to_dt('2026-05-26'), yyyymmdd_to_dt('2026-06-15')],
    ['202609', yyyymmdd_to_dt('2026-06-16'), yyyymmdd_to_dt('2026-06-29')],
    ['202610', yyyymmdd_to_dt('2026-06-30'), yyyymmdd_to_dt('2026-07-20')],
    ['202611', yyyymmdd_to_dt('2026-07-21'), yyyymmdd_to_dt('2026-08-10')],
    ['202612', yyyymmdd_to_dt('2026-08-11'), yyyymmdd_to_dt('2026-08-31')],
    ['202613', yyyymmdd_to_dt('2026-09-01'), yyyymmdd_to_dt('2026-09-21')],
    ['202614', yyyymmdd_to_dt('2026-09-22'), yyyymmdd_to_dt('2026-10-13')],
    ['202615', yyyymmdd_to_dt('2026-10-14'), yyyymmdd_to_dt('2026-11-02')],
    ['202616', yyyymmdd_to_dt('2026-11-03'), yyyymmdd_to_dt('2026-11-30')],
    ['202617', yyyymmdd_to_dt('2026-11-30'), yyyymmdd_to_dt('2026-12-25')],
]

datas_inicio = [ciclo[1] for ciclo in ciclos_list]


# Função de descoberta
def get_ciclo_from_dt(dt_input: datetime) -> str:
    idx = bisect_right(datas_inicio, dt_input) - 1
    if 0 <= idx < len(ciclos_list):
        codigo, inicio, fim = ciclos_list[idx]
        if inicio <= dt_input <= fim:
            return codigo
    return ""


# datestr é assumido estar no formato '%Y-%m-%d'
def get_ciclo_from_yyyymmdd(datestr: str) -> str:
    return get_ciclo_from_dt(datetime.strptime(datestr, '%Y-%m-%d'))


def captacao_extendida(dia: datetime = datetime.today()-timedelta(days=1)) -> List[str]:
    """Retorna uma lista de um ou dois ciclos. O primeiro ciclo é relativo à data-12, e o segundo à data

    Args:
        dia (datetime, optional): data de entrada. Valor padrao: datetime.today().

    Returns:
        list: lista de um ou dois ciclos para a extracao do relatório.
    """
    data_1 = dia - timedelta(days=12)
    data_2 = dia
    
    # Busca os ciclos
    c1 = get_ciclo_from_dt(data_1)
    c2 = get_ciclo_from_dt(data_2)
    
    # Cria o set para remover duplicatas
    ciclos = {c1, c2}
    
    # CORREÇÃO: Remove string vazia caso exista
    ciclos.discard("")
    
    return list(ciclos)


def get_year_from_ciclo(ciclo: str) -> str:
    return ciclo[:4]


def get_cycle_number(ciclo: str) -> str:
    return ciclo[4:6]


def get_previous_cycle(ciclo: str) -> str:
    """Example: 202511 -> 202411"""
    year = int(get_year_from_ciclo(ciclo))
    return str(year-1) + ciclo[-2:]
