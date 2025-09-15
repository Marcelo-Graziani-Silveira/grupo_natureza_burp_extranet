#from _Modulo_natureza import config as c 
from _Modulo_natureza import file_interactions as f
from _Modulo_natureza import transform_utils as tu
from _Modulo_natureza import monitoramento_rpa_post
import re
import pandas as pd
import os
from datetime import datetime

def extranet_omni_transform():
    # Caminho de download
    #path = c.get_file_path(os.path.join('C:\\Bots\\bot_indicadores', 'path.json'))
    path = c.get_file_path(os.path.join(os.path.dirname(__file__), 'path.json'))

    # Arquivos para tratar
    Arquivo_xlsx = f.list_file_today(path['rawdata'])

    # Dicionário de tipos de dados por coluna
    dicionario_dtype = {
        'pdv': 'str',
        'cod_pedido': 'str',
        'separado_prazo': 'str',
        'data_aprovacao': 'timestamp',
        'data_prometida_consumidor': 'timestamp',
        'data_pronto_retirada':'timestamp',
        'tempo_medio_separacao':'str',
        'quebra_estoque': 'str',
        'expirado_nao_retirado': 'str',
        'arquivo_origem':'str',
        'dt_carga':'timestamp'

    }

    mapeamento = {
        'PDV':'pdv',
        'COD DO PEDIDO':'cod_pedido',
        'SEPARADO NO PRAZO?':'separado_prazo',
        'DATA DE APROVAÇÃO':'data_aprovacao',
        'DATA PROMETIDA AO CONSUMIDOR':'data_prometida_consumidor',
        'DATA PRONTO PARA RETIRADA':'data_pronto_retirada',
        'TEMPO MÉDIO DE SEPARAÇÃO':'tempo_medio_separacao',
        'QUEBRA DE ESTOQUE ':'quebra_estoque',
        'EXPIRADO NÃO RETIRADO':'expirado_nao_retirado',

    }


    for file in Arquivo_xlsx:
        df = pd.read_excel(file, sheet_name='DETALHAMENTO DOS PEDIDOS', header = [1])
        df_filtros = pd.read_excel(file, sheet_name='FILTROS')
        nome = os.path.basename(file)
        df = df.rename(columns={k: v for k, v in mapeamento.items() if v is not None})
        df['arquivo_origem'] = nome
        df['dt_carga'] = datetime.now()
        df = df[list(dicionario_dtype.keys())]
        df_tratado = tu.normalize_dataframe(df)
        df_tratado = tu.convert_dataframe_types(df_tratado, dicionario_dtype)
        df_tratado.to_csv(os.path.join(path['tratado'], nome.replace(".xlsx", ".csv")), sep=';', index=False, encoding='utf-8')

# Monitoramento
monitoramento_rpa_post.monitorar_rpa(extranet_omni_transform, 'bot_extranet_omni')