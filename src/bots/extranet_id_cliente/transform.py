from _Modulo_natureza import config as c 
from _Modulo_natureza import file_interactions as f
from _Modulo_natureza import transform_utils as tu
import pandas as pd
import os
from datetime import datetime
import re
from _Modulo_natureza import monitoramento_rpa_post

def transform():
    # Caminho de download
    #path = c.get_file_path(os.path.join('C:\\Bots\\bot_indicadores', 'path.json'))
    path = c.get_file_path(os.path.join(os.path.dirname(__file__), 'path.json'))


    # Arquivos para tratar
    Arquivo_xlsx = f.list_file_today(path['rawdata'])

    # Dicionário de tipos de dados por coluna
    dicionario_dtype = {
        'data': 'timestamp',
        'pdv': 'str',
        'atendimentos_id_cliente': 'int64',
        'atendimentos_cpf': 'float64',
        'boletos_id': 'int64',
        'total_boletos': 'int64',
        'boletos_indevido': 'int64',
        'arquivo_origem':'str',
        'dt_carga':'timestamp'

    }

    mapeamento = {
        'Unnamed: 0_level_0_PDV': 'pdv',
        'ATENDIMENTOS NO ID CLIENTE_PERÍODO ATUAL': 'atendimentos_id_cliente',
        'ATENDIMENTOS COM CPF (%)_PERÍODO ATUAL': 'atendimentos_cpf',
        'BOLETOS ID_PERÍODO ATUAL': 'boletos_id',
        'TOTAL BOLETOS_PERÍODO ATUAL': 'total_boletos',
        'BOLETOS ID CLIENTE USO INDEVIDO_PERÍODO ATUAL': 'boletos_indevido'
    }
    dicionario_dtype_consultor = {
        'data': 'timestamp',
        'consultor': 'str',
        'atendimentos_id_cliente': 'int64',
        'boletos_id': 'int64',
        'total_boletos': 'int64',
        'boletos_indevido': 'int64',
        'arquivo_origem':'str',
        'dt_carga':'timestamp'

    }

    mapeamento_consultor = {
        'CONSULTOR': 'consultor',
        'ATENDIMENTOS NO ID CLIENTE': 'atendimentos_id_cliente',
        'BOLETOS ID': 'boletos_id',
        'TOTAL BOLETOS': 'total_boletos',
        'BOLETOS ID CLIENTE USO INDEVIDO': 'boletos_indevido'
    }



    for file in Arquivo_xlsx:
        # Usar header=[0,1] para ler os dois headers, sem skiprows para manter todas as linhas
        df = pd.read_excel(file, sheet_name='PDV', header=[0,1])
        df_filtros = pd.read_excel(file, sheet_name='FILTROS')
        match = re.search(r'\d{2}/\d{2}/\d{4}', df_filtros['SELEÇÃO'][1])
        nome = os.path.basename(file)
        primeira_data = match.group(0)
        data_formatada = datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
        df.columns = ['_'.join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
        df = df.rename(columns={k: v for k, v in mapeamento.items() if v is not None})
        df['data'] =  data_formatada
        df['arquivo_origem'] = nome
        df['dt_carga'] = datetime.now()
        # Filtrar apenas colunas que existem no DataFrame
        colunas_disponiveis = [col for col in dicionario_dtype.keys() if col in df.columns]
        df = df[colunas_disponiveis]
        df_tratado = tu.normalize_dataframe(df)
        df_tratado = tu.convert_dataframe_types(df_tratado, dicionario_dtype)
        df_tratado.to_csv(os.path.join(path['tratado_pdv'], nome.replace(".xlsx", ".csv")), sep=';', index=False, encoding='utf-8')

        df = pd.read_excel(file, sheet_name='CONSULTOR')
        df_filtros = pd.read_excel(file, sheet_name='FILTROS')
        primeira_data = match.group(0)
        data_formatada = datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
        df = df.rename(columns={k: v for k, v in mapeamento_consultor.items() if v is not None})
        df['data'] =  data_formatada
        df['arquivo_origem'] = nome
        df['dt_carga'] = datetime.now()
        # Filtrar apenas colunas que existem no DataFrame
        colunas_disponiveis_consultor = [col for col in dicionario_dtype_consultor.keys() if col in df.columns]
        df = df[colunas_disponiveis_consultor]
        df_tratado = tu.normalize_dataframe(df)
        df_tratado = tu.convert_dataframe_types(df_tratado, dicionario_dtype_consultor)
        df_tratado.to_csv(os.path.join(path['tratado_consultor'], nome.replace(".xlsx", ".csv")), sep=';', index=False, encoding='utf-8')

# Monitoramento
monitoramento_rpa_post.monitorar_rpa(transform, 'bot_id_cliente')