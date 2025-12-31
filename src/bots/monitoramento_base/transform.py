# from _Modulo_natureza import config as c 
from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
import pandas as pd
import os
import warnings
import numpy as np
import openpyxl.worksheet._reader  # Importa o módulo interno do openpyxl

warnings.filterwarnings("ignore")

# --- MONKEY PATCH (Correção da biblioteca em tempo de execução) ---
# Isso impede que o openpyxl trave quando encontrar 'Infinity' no Excel
def patched_cast_number(value):
    try:
        # Se for um dos valores problemáticos, retorna 0 imediatamente
        if value in ('Infinity', '+Infinity', '-Infinity', 'inf', '-inf', '#DIV/0!'):
            return 0
        # Tenta converter para inteiro (comportamento original)
        return int(value)
    except ValueError:
        try:
            # Se falhar int, tenta float
            return float(value)
        except ValueError:
            # Se falhar tudo, retorna 0 (segurança total)
            return 0

# Aplica a correção na função _cast_number do openpyxl
openpyxl.worksheet._reader._cast_number = patched_cast_number
# -----------------------------------------------------------------

def transform():
    def tratamento(df, nome):
        # Renomeia colunas
        df.columns = [
            'codigo_pdv', 'base_total', 'base_ativa', 'ativos_base_total', 
            'base_multimarca', 'reais_por_ativo', 'inativos_i1_i3', 
            'inativos_i4_i6', 'percentual_atividade_total', 'percentual_churn', 
            'inicios', 'reinicios', 'i6_recuperados', 'perda_base'
        ]
        
        # Remove linha de TOTAL
        df.drop(df[df['codigo_pdv'] == 'TOTAL'].index, inplace=True)
        
        # Garante limpeza de qualquer resíduo antes de converter
        df.fillna(0, inplace=True)
        df.replace([np.inf, -np.inf], 0, inplace=True)
        
        # Conversão de tipos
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
        
        # Metadados
        df['ciclo'] = nome.split('_')[-1].replace('-', '/').replace('.csv','')
        df['arquivo_origem'] = nome
        
        return df

    path = setup_download_paths(subdirname='monitoramento_base')
    files = list_file_today(path['rawdata'])

    for file in files:
        # Agora usamos 'openpyxl' (padrão) mas com a nossa correção aplicada acima
        df = pd.read_excel(
            file, 
            sheet_name='MONITORAMENTO POR PDV',
            engine='openpyxl',
            # read_only=False é importante para o openpyxl carregar tudo e usar nossa função corrigida
            engine_kwargs={'read_only': False} 
        )
        
        nome = os.path.basename(file).replace('.xlsx', '.csv')
        df = tratamento(df, nome)
        df.to_csv(os.path.join(path['tratado'], nome), sep=';', encoding='utf-8', index=False)

if __name__ == "__main__":
    transform()
    