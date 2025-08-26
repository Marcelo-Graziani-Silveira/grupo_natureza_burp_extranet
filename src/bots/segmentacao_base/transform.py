from _Modulo_natureza import config as c 
from _Modulo_natureza import file_interactions as f
from _Modulo_natureza import monitoramento_rpa_post
import pandas as pd
import os
import warnings
from unidecode import unidecode
warnings.filterwarnings("ignore")

def segmentacao_base_trasnform():
    def tratamento(df, file, colunas):
        df.columns = ['tier'] + colunas
        
        aux = file[20:].split('_')
        base = aux[0]
        ciclo = aux[1].replace('.csv', '')
        nome_arquivo = file.replace('xlsx', 'csv')
        
        df['base'] = base
        df['ciclo'] = ciclo
        df['arquivo_origem'] = nome_arquivo
        
        return df

    path = c.get_file_path(os.path.join(os.path.dirname(__file__), 'path.json'))

    files = f.list_file_today(path['rawdata'])

    for file in files:
        sheets = pd.ExcelFile(file).sheet_names
        try:
            if len(sheets) > 1:
                df = pd.read_excel(file, sheet_name=sheets[-1], skiprows=[0])
                colunas = list(map(str.lower, [x for x in df.columns.tolist() if 'Unnamed' not in x]))
                colunas = list(map(unidecode, colunas))
                colunas = [x.replace(' ', '_') for x in colunas]
                
                n = df.shape[1]  # Número total de colunas
                selected_columns = [0]

                # Adiciona colunas conforme o padrão desejado
                for i in range(n):
                    if i % 2 != 0:
                        selected_columns.append(i)
                
                df = pd.read_excel(file, sheet_name=sheets[-1], skiprows=[0, 1])
                df = df.iloc[:, selected_columns]
            else:
                continue
        except:
            continue
        
        nome = os.path.basename(file).replace('.xlsx', '.csv')
        df = tratamento(df, nome, colunas)
        df.to_csv(os.path.join(path['tratado'], nome), sep=';', encoding='utf-8', index=False)

# Monitoramento
monitoramento_rpa_post.monitorar_rpa(segmentacao_base_trasnform, 'bot_vd_segmentacao_base')
