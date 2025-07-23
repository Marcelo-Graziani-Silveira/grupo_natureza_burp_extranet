#from _Modulo_natureza import config as c 
from utils.file_interactions import list_file
from datetime import datetime, timedelta
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
import pandas as pd
import zipfile
import os
import re
#from _Modulo_natureza import monitoramento_rpa_post
from utils.path import setup_download_paths

dicionario_dtype = {
    'sku': 'str',
    'sku_para': 'str',
    'descricao': 'str',
    'categoria': 'str',
    'classe': 'str',
    'fases_produto': 'str',
    'data_lancamento': 'timestamp',
    'data_desativacao': 'timestamp',
    'pdv': 'str',
    'estoque_atual': 'int64',
    'estoque_em_transito': 'int64',
    'pedido_pendente': 'int64',
    'cobertura_alvo': 'float64',
    'estoque_de_seguranca': 'int64',
    'ddv_previsto': 'float64',
    'cobertura_atual': 'float64',
    'cobertura_atual_mais_transito': 'float64',
    'cobertura_projetada': 'float64',
    'marca': 'str',
    'segmento': 'str'
}

mapeamento = {
    'SKU': 'sku',
    'SKU_PARA': 'sku_para',
    'DESCRICAO': 'descricao',
    'CATEGORIA': 'categoria',
    'CLASSE': 'classe',
    'FASES PRODUTO': 'fases_produto',
    'LANCAMENTO': 'data_lancamento',
    'DESATIVACAO': 'data_desativacao',
    'PDV': 'pdv',
    'ESTOQUE ATUAL': 'estoque_atual',
    'ESTOQUE EM TRANSITO': 'estoque_em_transito',
    'PEDIDO PENDENTE': 'pedido_pendente',
    'COBERTURA ALVO': 'cobertura_alvo',
    'ESTOQUE DE SEGURANCA': 'estoque_de_seguranca',
    'DDV PREVISTO': 'ddv_previsto',
    'COBERTURA ATUAL': 'cobertura_atual',
    'COBERTURA ATUAL + TRANSITO': 'cobertura_atual_mais_transito',
    'COBERTURA PROJETADA': 'cobertura_projetada',
    'MARCA': 'marca',
    'SEGMENTO': 'segmento'
}

def transform():
    # Lista de palavras-chave para definir a marca OUI
    marca_oui = {"OUI": ['OUI', 'O.U.I']}

    # Definir a marca (a lógica é manter os nomes das abas, excepto quando a descrição cumprir o dic definido em marcas_oui)
    def definir_marca(descricao, aba):
        # Primeiro verifica se a descrição contém as palavras-chave definidas
        for palavra in marca_oui['OUI']:
            if palavra.lower() in descricao.lower(): # Verifica se a palavra-chave aparece na descrição
                return 'OUI'
        # Se não for OUI então a marca é nome da aba
            return aba

    # Função para descompactar arquivos ZIP
    def unzip_file(zip_path, extract_to):
        """
        Descompacta um arquivo ZIP no diretório especificado.
        
        :param zip_path: Caminho do arquivo ZIP.
        :param extract_to: Diretório onde os arquivos serão extraídos.
        """
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_to)
                print(f"Arquivo '{zip_path}' extraído para: {extract_to}")
        except zipfile.BadZipFile:
            print(f"Erro: O arquivo ZIP '{zip_path}' está corrompido ou inválido.")
        except Exception as e:
            print(f"Erro ao descompactar '{zip_path}': {e}")

    # Juntar todos os arquivos CSV em um único e adicionar colunas 'marca' e 'segmento'
    def process_csv_files(base_dirs, output_file, output_file_completo):
        """
        Percorre as pastas, lê os arquivos CSV e os junta em um único DataFrame.
        Adiciona as colunas 'marca' (nome do arquivo) e 'segmento' (nome da pasta).
        
        :param base_dirs: Dicionário com as pastas onde os CSVs estão armazenados.
        :param output_file: Caminho para salvar o CSV consolidado.
        """
        all_data = []  # Lista para armazenar os DataFrames

        for segmento, pasta in base_dirs.items():
            if not os.path.exists(pasta):
                print(f"A pasta {pasta} não existe, pulando...")
                continue
            
            for arquivo in os.listdir(pasta):
                if arquivo.endswith(".csv"):  # Garante que só processamos arquivos CSV
                    file_path = os.path.join(pasta, arquivo)
                    
                    try:
                        # Ler CSV
                        df = pd.read_csv(file_path)
                        
                        # Adicionar colunas 'marca' (nome do arquivo sem extensão) e 'segmento' (pasta)
                        df["MARCA"] = df['DESCRICAO'].apply(definir_marca, aba= os.path.splitext(arquivo)[0])  # Remove ".csv"
                        df["SEGMENTO"] = segmento  # Nome da pasta

                        # Adicionar à lista
                        all_data.append(df)
                        print(f"Arquivo processado: {arquivo}")
                    
                    except Exception as e:
                        print(f"Erro ao ler {arquivo}: {e}")

        # Concatenar todos os DataFrames em um único
        if all_data:
            final_df = pd.concat(all_data, ignore_index=True)
            final_df_completo = final_df.copy()
            final_df_completo = final_df_completo.rename(columns={k: v for k, v in mapeamento.items() if v is not None})
            final_df_completo = normalize_dataframe(final_df_completo)
            final_df_completo = convert_dataframe_types(final_df_completo, dicionario_dtype)
            final_df_completo['dt_carga'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            base_name = os.path.basename(output_file_completo)
            final_df_completo['arquivo_origem'] = base_name
            final_df = final_df[['SKU', 'SKU_PARA', 'DESCRICAO', 'CATEGORIA', 'CLASSE', 'FASES PRODUTO', 'LANCAMENTO', 'DESATIVACAO', 'MARCA', 'SEGMENTO']]
            final_df = final_df.drop_duplicates(subset=["SKU"])
            final_df['SKU_PARA'] = final_df['SKU_PARA'].str.replace('-', '')  # Remover espaços em branco
            final_df.columns = final_df.columns.str.lower().str.replace(' ', '_')
            final_df = normalize_dataframe(final_df)
            final_df['dt_carga'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            final_df.to_csv(output_file, sep=';', index=False, encoding='utf-8')
            final_df_completo.to_csv(output_file_completo, sep=';', index=False, encoding='utf-8')
            print(f"Arquivo consolidado salvo em: {output_file}")
            print(f"Arquivo consolidado completo salvo em: {output_file_completo}")
        else:
            print("Nenhum arquivo CSV válido encontrado.")
            return None

    # Caminho de download
    path = setup_download_paths(subdirname='mar_estoque', extradirs=['tratado_loja', 'tratado_vd', 'tratado_completo'])

    # Arquivos para tratar
    Arquivos_zip= list_file(path['rawdata'])

    # Descompactando arquivo zip

    # Loop para descompactar os arquivos ZIP no diretório correto
    for Arquivo in Arquivos_zip:
        if "loja" in Arquivo:
            unzip_file(Arquivo, path["tratado_loja"])
        else:
            unzip_file(Arquivo, path["tratado_vd"])

    # Dicionário com as pastas a serem processadas
    pastas_csv = {
        "Loja": path['tratado_loja'],
        "Vendas Direta": path['tratado_vd']
    }

    # Caminho para salvar o CSV final
    output_csv = os.path.join(path['tratado'], "estoque_consolidado" + datetime.now().strftime('%Y-%m-%d') + ".csv")
    output_csv_completo = os.path.join(path['tratado_completo'], "estoque_completo" + datetime.now().strftime('%Y-%m-%d') + ".csv")

    # Executar o processamento
    process_csv_files(pastas_csv, output_csv, output_csv_completo)

# Monitoramento
if __name__ == "__main__":
    transform()