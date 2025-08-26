from _Modulo_natureza import config as c 
from _Modulo_natureza import file_interactions as f
from _Modulo_natureza import monitoramento_rpa_post
import pandas as pd
import os
import warnings
warnings.filterwarnings("ignore")

def monitoramento_base_transform():
    def tratamento(df, nome):
        df.columns = ['codigo_pdv', 'base_total', 'base_ativa', 'ativos_base_total', 'base_multimarca', 'reais_por_ativo', 'inativos_i1_i3', 'inativos_i4_i6', 'percentual_atividade_total', 'percentual_churn', 'inicios', 'reinicios', 'i6_recuperados', 'perda_base']
        df.drop(df[df['codigo_pdv'] == 'TOTAL'].index, inplace=True)
        
        df['codigo_pdv'] = df['codigo_pdv'].astype(int)
        df['base_total'] = df['base_total'].astype(int)
        df['base_ativa'] = df['base_ativa'].astype(int)
        df['ativos_base_total'] = df['ativos_base_total'].astype(int)
        df['base_multimarca'] = df['base_multimarca'].astype(int)
        df['reais_por_ativo'] = df['reais_por_ativo'].astype(float)
        df['inativos_i1_i3'] = df['inativos_i1_i3'].astype(int)
        df['inativos_i4_i6'] = df['inativos_i4_i6'].astype(int)
        df['percentual_atividade_total'] = df['percentual_atividade_total'].astype(float)
        df['percentual_churn'] = df['percentual_churn'].astype(float)
        df['inicios'] = df['inicios'].astype(int)
        df['reinicios'] = df['reinicios'].astype(int)
        df['i6_recuperados'] = df['i6_recuperados'].astype(int)
        df['perda_base'] = df['perda_base'].astype(int)
        df['ciclo'] = nome.split('_')[-1].replace('-', '/').replace('.csv','')
        df['arquivo_origem'] = nome
        
        return df

    path = c.get_file_path(os.path.join(os.path.dirname(__file__), 'path.json'))

    files = f.list_file_today(path['rawdata'])

    for file in files:
        
        df = pd.read_excel(file, sheet_name='MONITORAMENTO POR PDV')
        nome = os.path.basename(file).replace('.xlsx', '.csv')
        df = tratamento(df, nome)
        df.to_csv(os.path.join(path['tratado'], nome), sep=';', encoding='utf-8', index=False)

# Monitoramento
monitoramento_rpa_post.monitorar_rpa(monitoramento_base_transform, 'bot_monitoramento_base')