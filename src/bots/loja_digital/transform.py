from _Modulo_natureza import config as c 
from _Modulo_natureza import file_interactions as f
from _Modulo_natureza import transform_utils as tu
import re
import pandas as pd
import os
import datetime as dt

# Caminho de download
#path = c.get_file_path(os.path.join('C:\\Bots\\bot_fidelidade', 'path.json'))
path = c.get_file_path(os.path.join(os.path.dirname(__file__), 'path.json'))

# lista os arquivos que sofreram alteração na data atual
def list_file_today_key(root, keyword=None):
    """Lista os arquivos em um caminho que sofreram alguma alteração na data atual e contêm uma palavra-chave.

    Args:
        root (str): Caminho contendo os arquivos a serem listados.
        keyword (str, opcional): Palavra-chave para filtrar os arquivos pelo nome.

    Returns:
        list: Lista de arquivos no caminho que sofreram alteração na data atual e contêm a palavra-chave (se fornecida).
    """
    out = []
    today = dt.datetime.today().strftime('%d-%m-%Y')
    
    for path, subdirs, files in os.walk(root):
        for name in files:
            file = os.path.join(path, name)
            if dt.datetime.fromtimestamp(os.path.getmtime(file)).strftime('%d-%m-%Y') == today:
                if keyword is None or keyword.lower() in name.lower():
                    out.append(file)
    
    return out

# Arquivos para tratar
Arquivo_xlsx_active = list_file_today_key(path['rawdata'], 'active')
Arquivo_xlsx_receptive = list_file_today_key(path['rawdata'], 'receptive')

# Dicionário de tipos de dados por coluna
dicionario_dtype = {
    'data': 'timestamp',
    'origem': 'str',
    'cod_pdv': 'str',
    'clientes_encaminhados': 'int64',
    'clientes_atendidos': 'int64',
    'tme_ajustado': 'str',
    'clientes_convertidos': 'int64',
    'percentual_conversao': 'float64',
    'receita_reais': 'float64',
    'boleto_medio_reais': 'float64',
    'arquivo_origem': 'str',
    'dt_carga': 'timestamp'
}

# Mapeamento das colunas
mapeamento = {
    'PDV': 'cod_pdv',
    'CLIENTES ENCAMINHADOS': 'clientes_encaminhados',
    'CLIENTES ATENDIDOS': 'clientes_atendidos',
    'TME AJUSTADO': 'tme_ajustado',
    'CLIENTES CONVERTIDOS': 'clientes_convertidos',
    '% CONVERSÃO': 'percentual_conversao',
    'RECEITA (R$)': 'receita_reais',
    'BOLETO MEDIO (R$)': 'boleto_medio_reais'
}


# Função para tratar os arquivos xlsx e salvar em csv de origem active
for file in Arquivo_xlsx_active:
    df = pd.read_excel(file, sheet_name='PDV', skiprows= [1])
    df_filtros = pd.read_excel(file, sheet_name='FILTROS')
    match = re.search(r'\d{2}/\d{2}/\d{4}', df_filtros['SELEÇÃO'][1])
    nome = os.path.basename(file)
    primeira_data = match.group(0)
    data_formatada = dt.datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
    df = df.rename(columns={k: v for k, v in mapeamento.items() if v is not None})
    df['data'] =  data_formatada
    df['arquivo_origem'] = nome
    df['dt_carga'] = dt.datetime.now()
    df['origem'] = 'ativo'
    df = df[list(dicionario_dtype.keys())]
    df_tratado = tu.normalize_dataframe(df)
    df_tratado = tu.convert_dataframe_types(df_tratado, dicionario_dtype)
    df_tratado.to_csv(os.path.join(path['tratado'], nome.replace(".xlsx", ".csv")), sep=';', index=False, encoding='utf-8')

# Função para tratar os arquivos xlsx e salvar em csv de origem receptive
for file in Arquivo_xlsx_receptive:
    df = pd.read_excel(file, sheet_name='PDV', skiprows= [1])
    df_filtros = pd.read_excel(file, sheet_name='FILTROS')
    match = re.search(r'\d{2}/\d{2}/\d{4}', df_filtros['SELEÇÃO'][1])
    nome = os.path.basename(file)
    primeira_data = match.group(0)
    data_formatada = dt.datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
    df = df.rename(columns={k: v for k, v in mapeamento.items() if v is not None})
    df['data'] =  data_formatada
    df['arquivo_origem'] = nome
    df['dt_carga'] = dt.datetime.now()
    df['origem'] =  'receptivo'
    df = df[list(dicionario_dtype.keys())]
    df_tratado = tu.normalize_dataframe(df)
    df_tratado = tu.convert_dataframe_types(df_tratado, dicionario_dtype)
    df_tratado.to_csv(os.path.join(path['tratado'], nome.replace(".xlsx", ".csv")), sep=';', index=False, encoding='utf-8')
