from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
from utils.path import get_creds_from_json
import psycopg2 
import os

def load():
    ## Conectando no banco ##
    params = get_creds_from_json(credfile='connectioneverest.json')
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    ## Setando caminho com os arquivos nao tratados e tratados ##
    path = setup_download_paths(subdirname='segmentacao_base')

    ## Listando arquivos tratados para serem inseridos no banco ##
    files = list_file_today(path['tratado'])  

    ## Nome da tabela onde os dados serão inseridos ##
    nome_tabela = 'vd_segmentacao_base'

    for file in files:
        
        ## Nome do arquivo que sera inserido na tabela ##
        ## Nota: O código funciona tanto com arquivos que tinham PDV no nome (formato antigo)
        ## quanto com arquivos sem PDV (formato novo). O nome do arquivo é usado apenas
        ## para identificar registros a serem deletados baseado no campo 'arquivo_origem'
        nome_arquivo = os.path.basename(file)
        
        ## SQL para deletar da tabela baseado no nome do arquivo ##
        sql_delete = f"delete from {nome_tabela} where arquivo_origem = '{nome_arquivo}'"
        
        ## Executando delete ##
        cursor.execute(sql_delete)
        
        ## Lendo header do csv para pegar nome colunas ##
        with open(file, 'r', encoding='utf-8') as f:
            header = f.readline().strip()
        
        colunas = header.replace(';', ',')
        
        ## Comando SQL COPY para inserir dados do arquivo CSV na tabela ##
        copy_sql = f"""
            COPY {nome_tabela} ({colunas})
            FROM stdin WITH CSV HEADER DELIMITER as ';'
            """
        
        with open(file, 'r', encoding='utf-8') as f:
                cursor.copy_expert(sql=copy_sql, file=f)

    ## Feche o cursor e a conexão ##
    cursor.close()
    conn.close()

# Monitoramento
if __name__ == "__main__":
    load()

