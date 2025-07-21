from utils.path import setup_download_paths
from utils.file_interactions import list_file_today
from utils.config import get_connection_params
#from _Modulo_natureza import monitoramento_rpa_post
import psycopg2 
import pandas as pd
import os

def load():
    #Conectando no banco
    params = get_connection_params()
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    # Função para substituir NaT por None em uma linha
    def replace_nat_with_none(row):
        return tuple(None if pd.isna(value) else value for value in row)

    #Setando caminho com os arquivos nao tratados e tratados
    path = setup_download_paths(subdirname='mar_estoque', extradirs=['tratado_loja', 'tratado_vd'])

    #Listando arquivos tratados para serem inseridos no banco
    files = list_file_today(path['tratado'])  

    # Nome da tabela onde os dados serão inseridos
    nome_tabela = 'extranet_mar_estoque'

    # Consulta ao banco para capturar os valores de sku já existentes
    query = f"SELECT sku FROM rawdata.{nome_tabela};"
    cursor.execute(query)
    db_data = cursor.fetchall()

    # Converter os dados do banco em um DataFrame para facilitar a comparação
    db_df = pd.DataFrame(db_data, columns=['sku'])

    # Carregar o arquivo CSV completo no DataFrame
    csv_file = files[0]  # Primeiro arquivo CSV (ajuste se necessário)
    csv_df = pd.read_csv(csv_file, sep=';', encoding='utf-8')  # Carregar os dados como string

    # Lista das colunas para inserção no banco
    lista_colunas = csv_df.columns.tolist()

    # Converter 'sku' para inteiro
    csv_df['sku'] = pd.to_numeric(csv_df['sku'], errors='coerce')

    # Comparação de dados
    # Identificar SKUs novos (não presentes no banco)
    skus_no_banco = set(db_df['sku'])
    novos = csv_df[~csv_df['sku'].isin(skus_no_banco)]

    # Substituir NaN/NaT por None
    novos = novos.where(pd.notnull(novos), None)

    # Inserir os novos registros no banco
    if not novos.empty:
        # Criar lista de tuplas para inserção
        novos_data = [replace_nat_with_none(row) for row in novos[lista_colunas].to_numpy()]

        cursor.executemany(
            f"""
            INSERT INTO extranet_mar_estoque ({', '.join(lista_colunas)}) 
            VALUES ({', '.join(['%s'] * len(lista_colunas))})
            """,
            novos_data
        )
        conn.commit()
        print(f"{cursor.rowcount} novos registros inseridos na tabela `extranet_mar_estoque`.")

    # Fechar conexão com o banco
    cursor.close()
    conn.close()

# Monitoramento
if __name__ == "__main__":
    load()