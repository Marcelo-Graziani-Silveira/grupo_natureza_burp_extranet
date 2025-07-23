#from _Modulo_natureza import config as c 
from utils.file_interactions import list_file_today
from datetime import datetime, timedelta
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
import pandas as pd
import unidecode
import os
from utils.path import setup_download_paths

dicionario_dtype = {
    'ciclo': 'int64',
    'unidade_de_negocio': 'str',
    'marca': 'str',
    'codigo': 'str',  # Mantido como 'str' para suportar códigos com letras
    'descricao': 'str',
    'preco_cose': 'float64',
    'preco_ssp': 'float64',
    'preco_nne': 'float64',
    'catalogo': 'str', # Alterado para 'str', pois o valor é 'nao'
    'promocionado': 'bool',
    'vdf': 'bool', # Alterado para 'bool', pois o valor é 'True'
    'sortimento_p': 'str', # Alterado para 'str', pois o valor é 'sortido'
    'sortimento_m': 'str', # Alterado para 'str', pois o valor é 'sortido'
    'sortimento_g': 'str', # Alterado para 'str', pois o valor é 'sortido'
    'arquivo_origem': 'str',
    'dt_carga': 'timestamp' # Adicionada nova coluna de data/hora
}

def process_csv_files(base_dirs, output_file):
        """
        Percorre as pastas, lê os arquivos CSV e os junta em um único DataFrame.
        
        :param base_dirs: Dicionário com as pastas onde os CSVs estão armazenados.
        :param output_file: Caminho para salvar o CSV consolidado.
        """
        all_data = []  # Lista para armazenar os DataFrames

        for local, pasta in base_dirs.items():
            if not os.path.exists(pasta):
                print(f"A pasta {pasta} não existe, pulando...")
                continue
            
            for arquivo in list_file_today(pasta):
                if arquivo.endswith(".csv"):  # Garante que só processamos arquivos CSV
                    file_path = os.path.join(pasta, arquivo)
                    
                    try:
                        # Ler CSV
                        df = pd.read_csv(file_path)
                        all_data.append(df)
                        print(f"Arquivo processado: {arquivo}")
                    
                    except Exception as e:
                        print(f"Erro ao ler {arquivo}: {e}")

        # Concatenar todos os DataFrames em um único
        if all_data:
            final_df = pd.concat(all_data, ignore_index=True)
            base_name = os.path.basename(output_file)
            final_df['arquivo_origem'] = base_name
            final_df.columns = [unidecode.unidecode(col) for col in final_df.columns.str.lower().str.replace(' ', '_')]
            print(final_df.columns)
            final_df = normalize_dataframe(final_df)
            final_df['dt_carga'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            final_df = convert_dataframe_types(final_df, dicionario_dtype)
            final_df.to_csv(output_file, sep=';', index=False, encoding='utf-8')
            print(f"Arquivo consolidado salvo em: {output_file}")
        else:
            print("Nenhum arquivo CSV válido encontrado.")
            return None
        
def transform():
    path = setup_download_paths(subdirname='mfe_portfolio')
    base_dirs = {"rawdata": path['rawdata']}
    print(path['rawdata'])
    output_file = os.path.join(path['tratado'], 'mfe_portfolio' + datetime.now().strftime('%Y%m%d') + '.csv')
    process_csv_files(base_dirs, output_file)

if __name__ == "__main__":
    transform()