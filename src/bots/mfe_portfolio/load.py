from utils.path import setup_download_paths
from utils.file_interactions import list_file_today
from utils.path import get_creds_from_json
import psycopg2 
import pandas as pd
import os

def load():
    #Conectando no banco
    params = get_creds_from_json(credfile='connectioneverest.json')
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    #Setando caminho com os arquivos nao tratados e tratados
    path = setup_download_paths(subdirname='mfe_portfolio')

    #Listando arquivos tratados para serem inseridos no banco
    files = list_file_today(path['tratado'])  

    # Nome da tabela onde os dados serão inseridos
    nome_tabela = 'extranet_mfe_portfolio'

    # base name do arquivo
    base_name = os.path.basename(files[0])

    # Deleta dados da tabela que tem o arquivo_origem igual ao arquivo que está sendo carregado
    query_delete = f"DELETE FROM rawdata.{nome_tabela} WHERE arquivo_origem = '{base_name}'"
    cursor.execute(query_delete)

    #Lendo header do csv para pegar nome colunas
    with open(files[0], 'r', encoding='utf-8') as f:
        header = f.readline().strip()
    
    lista_colunas = header.split(';')

    # Comando SQL COPY para inserir dados do arquivo CSV na tabela
    copy_sql = f"""
        COPY {nome_tabela} ({', '.join(lista_colunas)})
        FROM stdin WITH CSV HEADER DELIMITER as ';'
        """
    # Executando o comando COPY
    with open(files[0], 'r', encoding='utf-8') as f:
        cursor.copy_expert(sql=copy_sql, file=f)

    # Fechar conexão com o banco
    cursor.close()
    conn.close()

# Monitoramento
if __name__ == "__main__":
    load()
