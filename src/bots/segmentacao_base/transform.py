#from _Modulo_natureza import config as c 
from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
import pandas as pd
import os
import warnings
from unidecode import unidecode
warnings.filterwarnings("ignore")

def transform():
    def tratamento(df, file, colunas):
        df.columns = ['tier'] + colunas
        
        # Código comentado: versão antiga que processava arquivos com PDV no nome
        # Formato antigo: vd_segmentacao_base_{pdv}_{ciclo}-{ano}.xlsx
        # aux = file[20:].split('_')
        # base = int(aux[0])  # Era o código do PDV específico como INTEGER (ex: 20022 ou 22628)
        # ciclo = aux[1].replace('.csv', '')
        # nome_arquivo = file.replace('xlsx', 'csv')
        # 
        # df['base'] = base  # Campo 'base' recebia o código do PDV específico (INTEGER)
        # df['ciclo'] = ciclo
        # df['arquivo_origem'] = nome_arquivo
        
        # Versão ativa: processamento para arquivos sem PDV no nome
        # Formato novo: vd_segmentacao_base_{ciclo}-{ano}.xlsx
        aux = file[20:].replace('.csv', '')  # Remove 'vd_segmentacao_base_' (20 chars) e extensão
        ciclo = aux  # O ciclo já está no formato correto (ex: '11-2025')
        nome_arquivo = file.replace('xlsx', 'csv')
        
        # Para manter compatibilidade com constraint NOT NULL e tipo INTEGER, 'base' recebe 0
        # (antes era o código do PDV específico como 20022 ou 22628)
        # Valor 0 indica que não há filtro por PDV específico (todos os PDVs)
        df['base'] = 0  # Valor numérico padrão indicando que não há filtro por PDV específico
        df['ciclo'] = ciclo
        df['arquivo_origem'] = nome_arquivo
        
        return df

    path = setup_download_paths(subdirname='segmentacao_base')

    files = list_file_today(path['rawdata'])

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

if __name__ == "__main__":
    transform()
