import pandas as pd
import os
import datetime as dt
from .path_utils import ciclos_path

def get_ciclos_dataframe():
    """Funcao para ler os arquivos de datas de ciclos e juntar todos em um dataframe.

    Returns:
        DataFrame: dataframe contendo as datas de todos os ciclos a partir de 2023.
    """
    
    path = ciclos_path
    files = os.listdir(path)
    data = []
    
    for file in files:
        df = pd.read_csv(os.path.join(path, file), sep=';', encoding='utf-8', parse_dates=['Inicio', 'Fim'])
        data.append(df)
    
    df = pd.concat(data)
    
    return df

def get_ciclo(data, ciclos=get_ciclos_dataframe()):
    """Funcao que retorna o ciclo da data usada como parametro.

    Args:
        data (datetime.datetime): data de entrada.
        ciclos (DataFrame, optional): dataframe contendo os ciclos e suas datas. Valor padrao vem do retorno da funcao get_ciclos_dataframe().

    Returns:
        str: retorna o ciclo da data de entrada.
    """
    
    for i in range(len(ciclos)):
        inicio = ciclos.iloc[i]['Inicio']
        fim = ciclos.iloc[i]['Fim']
        if inicio <= data <= fim + dt.timedelta(days=1):
            ciclo = ciclos.iloc[i]['Ciclo']
    return ciclo

def get_ciclo_extracao(dia=dt.datetime.today() - dt.timedelta(days=1)):
    """Funcao que retorna os ciclos que serao extraidos durante o processo levando em consideracao periodo de ciclo extendido.

    Args:
        dia (datetime.datetime, optional): data de entrada. Valor padrao: dt.datetime.today().

    Returns:
        list: lista contendo todos os ciclos para a extracao do arquivo ou relatorio.
    """
    
    data_primeiro_ciclo = dia - dt.timedelta(days=12)
    data_segundo_ciclo = dia
    
    datas = [data_segundo_ciclo, data_primeiro_ciclo]
    
    ciclos = []
    for data in datas:
        ciclos.append(get_ciclo(data))
        
    return list(set(ciclos))

def get_data_inicial_ciclo(ciclo, ciclos=get_ciclos_dataframe()):
    """Funcao que retorna a data inicial do ciclo usado como parametro.

    Args:
        ciclo (str): ciclo usado como parametro
    
    Returns:
        str: data inicial do ciclo
    """
    
    data_inicial = list(ciclos.loc[ciclos['Ciclo'] == ciclo]['Inicio'])[0]
    data_inicial = data_inicial.strftime('%d/%m/%Y')
    
    return data_inicial

def get_data_final_ciclo(ciclo, ciclos=get_ciclos_dataframe()):
    """Funcao que retorna a data final do ciclo usado como parametro.

    Args:
        ciclo (str): ciclo usado como parametro
    
    Returns:
        str: data final do ciclo
    """
    
    data_final = list(ciclos.loc[ciclos['Ciclo'] == ciclo]['Fim'])[0]
    data_final = data_final.strftime('%d/%m/%Y')
    
    return data_final

def get_ciclo_e_data(filtro_ciclos, qtd_dias=10):
    
    ciclo_e_data = []
    
    for ciclo in filtro_ciclos:
        data = dt.datetime.strptime(get_data_inicial_ciclo(ciclo), '%d/%m/%Y')
        # data_inicial = data
        data_max = dt.datetime.today()
        parte = 1
        while data < data_max:
            data_inicial = data
            data_final = data + dt.timedelta(days=qtd_dias)
            
            if data_final > data_max:
                data_final = data_max
            
            dict_ciclo = {'ciclo': ciclo, 'data_inicial': data_inicial.strftime('%d/%m/%Y'), 'data_final': data_final.strftime('%d/%m/%Y'), 'parte': parte}
            ciclo_e_data.append(dict_ciclo)
            parte = parte + 1
            data = data + dt.timedelta(days=qtd_dias+1)
            
    return ciclo_e_data

def get_ciclo_e_data_desempenho_vendedor_historico(filtro_ciclos, qtd_dias=15):
    
    ciclo_e_data = []
    
    for ciclo in filtro_ciclos:
        data = dt.datetime.strptime(get_data_inicial_ciclo(ciclo), '%d/%m/%Y')
        # data_inicial = data
        data_max = data_max = dt.datetime.strptime(get_data_final_ciclo(ciclo), '%d/%m/%Y')
        parte = 1
        while data < data_max + dt.timedelta(days=qtd_dias+1):
            data_inicial = data
            data_final = data + dt.timedelta(days=qtd_dias)
            
            if data_final > data_max:
                data_final = data_max
            
            dict_ciclo = {'ciclo': ciclo, 'data_inicial': data_inicial.strftime('%d/%m/%Y'), 'data_final': data_final.strftime('%d/%m/%Y'), 'parte': parte}
            ciclo_e_data.append(dict_ciclo)
            parte = parte + 1
            data = data + dt.timedelta(days=qtd_dias+1)
            
    return ciclo_e_data

def get_ciclo_e_data_desempenho_vendedor(filtro_ciclos, qtd_dias=15):
    
    ciclo_e_data = []
    
    for ciclo in filtro_ciclos:
        data = dt.datetime.strptime(get_data_inicial_ciclo(ciclo), '%d/%m/%Y')
        # data_inicial = data
        #data_max = dt.datetime.today() - dt.timedelta(days = 2)
        data_max = dt.datetime.today()
        parte = 1
        while data < data_max:
            data_inicial = data
            data_final = data + dt.timedelta(days=qtd_dias)
            
            if data_final > data_max:
                data_final = data_max
            
            dict_ciclo = {'ciclo': ciclo, 'data_inicial': data_inicial.strftime('%d/%m/%Y'), 'data_final': data_final.strftime('%d/%m/%Y'), 'parte': parte}
            ciclo_e_data.append(dict_ciclo)
            parte = parte + 1
            data = data + dt.timedelta(days=qtd_dias+1)
            
    return ciclo_e_data

def get_ciclo_e_data_desempenho_vendedor_all(filtro_ciclos):
    
    ciclo_e_data = []
    
    for ciclo in filtro_ciclos:
        data_inicial = dt.datetime.strptime(get_data_inicial_ciclo(ciclo), '%d/%m/%Y')
        # data_inicial = data
        data_final = dt.datetime.strptime(get_data_final_ciclo(ciclo), '%d/%m/%Y')

        dict_ciclo = {'ciclo': ciclo, 'data_inicial': data_inicial.strftime('%d/%m/%Y'), 'data_final': data_final.strftime('%d/%m/%Y')}
        ciclo_e_data.append(dict_ciclo)
    return ciclo_e_data

def get_ciclo_e_data_completo(filtro_ciclos):
    """Retorna as datas completas do ciclo sem dividir em partes.
    
    Args:
        filtro_ciclos (list): lista de ciclos a serem processados
    
    Returns:
        list: lista de dicionários contendo ciclo e suas datas completas
    """
    ciclo_e_data = []
    
    for ciclo in filtro_ciclos:
        data_inicial = get_data_inicial_ciclo(ciclo)
        data_final = get_data_final_ciclo(ciclo)
        
        dict_ciclo = {
            'ciclo': ciclo,
            'data_inicial': data_inicial,
            'data_final': data_final
        }
        ciclo_e_data.append(dict_ciclo)
            
    return ciclo_e_data
