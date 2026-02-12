from _Modulo_natureza import config as c
from _Modulo_natureza import file_interactions as fi 
import psycopg2 
import os
from _Modulo_natureza import monitoramento_rpa_post

def load():
    print("=" * 60)
    print("INICIANDO CARGA (LOAD) - ID CLIENTE")
    print("=" * 60)

    # --- CONFIGURACAO MANUAL DOS CAMINHOS (APPDATA) ---
    # Caminho base igual ao usado no transform.py
    base_path = r'C:\Users\GNA\AppData\Local\.rpas_natureza_data\extranet_id_cliente'
    
    # Recriando o dicionario path manualmente
    path = {
        'tratado_pdv': os.path.join(base_path, 'tratado_pdv'),
        'tratado_consultor': os.path.join(base_path, 'tratado_consultor')
    }
    # --------------------------------------------------

    # Conectando no banco
    print("[1/3] Conectando ao banco de dados...")
    params = c.get_connection_params()
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()
    print("[OK] Conectado.")

    # =========================================================================
    # PARTE 1: TABELA PDV
    # =========================================================================
    
    # Listando arquivos tratados para serem inseridos no banco
    print(f"\n[2/3] Buscando arquivos PDV em: {path['tratado_pdv']}")
    files = fi.list_file_today(path['tratado_pdv'])  

    # Nome da tabela onde os dados serao inseridos
    nome_tabela = 'extranet_gi_id_cliente'

    if not files:
        print(f"[AVISO]: Nenhum arquivo encontrado para {nome_tabela} hoje.")
    else:
        print(f"[OK] Encontrado(s) {len(files)} arquivo(s). Iniciando carga...")

    for file in files:
        try:
            # Nome do arquivo que sera inserido na tabela (ajuste csv -> xlsx para o delete)
            nome_arquivo = os.path.basename(file)
            nome_arquivo_origem = nome_arquivo.replace(".csv", ".xlsx")
            
            print(f"Processando: {nome_arquivo}")

            # SQL para deletar da tabela baseado no nome do arquivo
            sql_delete = f"delete from {nome_tabela} where arquivo_origem = '{nome_arquivo_origem}'"
            cursor.execute(sql_delete)
            
            # Lendo header do csv para pegar nome colunas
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
            
            print(f" - Carga concluida para {nome_arquivo}")
        except Exception as e:
            print(f"[ERRO] ao carregar arquivo {file}: {e}")

    # =========================================================================
    # PARTE 2: TABELA CONSULTOR
    # =========================================================================

    # Listando arquivos tratados para serem inseridos no banco
    print(f"\n[3/3] Buscando arquivos CONSULTOR em: {path['tratado_consultor']}")
    files = fi.list_file_today(path['tratado_consultor'])  

    # Nome da tabela onde os dados serao inseridos
    nome_tabela = 'extranet_gi_id_cliente_consultor'

    if not files:
        print(f"[AVISO]: Nenhum arquivo encontrado para {nome_tabela} hoje.")
    else:
        print(f"[OK] Encontrado(s) {len(files)} arquivo(s). Iniciando carga...")

    for file in files:
        try:
            # Nome do arquivo que sera inserido na tabela
            nome_arquivo = os.path.basename(file)
            nome_arquivo_origem = nome_arquivo.replace(".csv", ".xlsx")
            
            print(f"Processando: {nome_arquivo}")
            
            # SQL para deletar da tabela baseado no nome do arquivo
            sql_delete = f"delete from {nome_tabela} where arquivo_origem = '{nome_arquivo_origem}'"
            cursor.execute(sql_delete)
            
            # Lendo header do csv para pegar nome colunas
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
            
            print(f" - Carga concluida para {nome_arquivo}")
        except Exception as e:
            print(f"[ERRO] ao carregar arquivo {file}: {e}")

    # Feche o cursor e a conexao
    print("\nFechando conexao com o banco...")
    cursor.close()
    conn.close()
    print("LOAD FINALIZADO COM SUCESSO.")

# Monitoramento
monitoramento_rpa_post.monitorar_rpa(load, 'bot_id_cliente')