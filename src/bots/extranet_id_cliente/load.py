from _Modulo_natureza import config as c
from _Modulo_natureza import file_interactions as fi 
import psycopg2 
import os
from _Modulo_natureza import monitoramento_rpa_post

def load():
    #Conectando no banco
    params = c.get_connection_params()
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    #Setando caminho com os arquivos nao tratados e tratados
    path = c.get_file_path(os.path.join(os.path.dirname(__file__), 'path.json'))

    #Listando arquivos tratados para serem inseridos no banco
    files = fi.list_file_today(path['tratado_pdv'])  

    # Nome da tabela onde os dados serão inseridos
    nome_tabela = 'extranet_gi_id_cliente'

    for file in files:
        
        # Nome do arquivo que sera inserido na tabela
        nome_arquivo = os.path.basename(file)
        nome_arquivo = nome_arquivo.replace(".csv", ".xlsx")
        
        #SQL para deletar da tabela baseado no nome do arquivo
        sql_delete = f"delete from {nome_tabela} where arquivo_origem = '{nome_arquivo}'"
        
        #Executando delete
        cursor.execute(sql_delete)
        
        #Lendo header do csv para pegar nome colunas
        with open(file, 'r', encoding='utf-8') as f:
            header = f.readline().strip()
        
        colunas = header.replace(';', ',')
        
        # Comando SQL COPY para inserir dados do arquivo CSV na tabela
        copy_sql = f"""
            COPY {nome_tabela} ({colunas})
            FROM stdin WITH CSV HEADER DELIMITER as ';'
            """
        
        with open(file, 'r', encoding='utf-8') as f:
                cursor.copy_expert(sql=copy_sql, file=f)

    #Listando arquivos tratados para serem inseridos no banco
    files = fi.list_file_today(path['tratado_consultor'])  

    # Nome da tabela onde os dados serão inseridos
    nome_tabela = 'extranet_gi_id_cliente_consultor'

    for file in files:
        
        # Nome do arquivo que sera inserido na tabela
        nome_arquivo = os.path.basename(file)
        nome_arquivo = nome_arquivo.replace(".csv", ".xlsx")
        
        #SQL para deletar da tabela baseado no nome do arquivo
        sql_delete = f"delete from {nome_tabela} where arquivo_origem = '{nome_arquivo}'"
        
        #Executando delete
        cursor.execute(sql_delete)
        
        #Lendo header do csv para pegar nome colunas
        with open(file, 'r', encoding='utf-8') as f:
            header = f.readline().strip()
        
        colunas = header.replace(';', ',')
        
        # Comando SQL COPY para inserir dados do arquivo CSV na tabela
        copy_sql = f"""
            COPY {nome_tabela} ({colunas})
            FROM stdin WITH CSV HEADER DELIMITER as ';'
            """
        
        with open(file, 'r', encoding='utf-8') as f:
                cursor.copy_expert(sql=copy_sql, file=f)

    # Feche o cursor e a conexão
    cursor.close()
    conn.close()
# Monitoramento
monitoramento_rpa_post.monitorar_rpa(load, 'bot_id_cliente')