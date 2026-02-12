import pandas as pd
import os
import psycopg2
from _Modulo_natureza import config as c
from _Modulo_natureza import file_interactions as f
from _Modulo_natureza import monitoramento_rpa_post

def get_database_metrics(cursor, tabela, arquivos):
    """
    Busca no banco a soma de total_boletos e contagem de linhas 
    para a lista de arquivos informada.
    """
    if not arquivos:
        return {}

    lista_arquivos_sql = "', '".join([a.replace('.csv', '.xlsx') for a in arquivos])
    
    query = f"""
        SELECT 
            arquivo_origem,
            SUM(total_boletos) as soma_boletos,
            COUNT(*) as qtd_linhas
        FROM {tabela}
        WHERE arquivo_origem IN ('{lista_arquivos_sql}')
        GROUP BY arquivo_origem
    """
    
    cursor.execute(query)
    resultados = cursor.fetchall()
    
    metricas_db = {}
    for row in resultados:
        metricas_db[row[0]] = {'soma': row[1] or 0, 'count': row[2] or 0}
        
    return metricas_db

def validate():
    print("=" * 60)
    print("INICIANDO VALIDACAO (DATA QUALITY) - ID CLIENTE")
    print("=" * 60)

    base_path = r'C:\Users\GNA\AppData\Local\.rpas_natureza_data\extranet_id_cliente'
    path_raw = os.path.join(base_path, 'rawdata')
    
    arquivos_excel = f.list_file_today(path_raw)
    
    if not arquivos_excel:
        print("AVISO: Nenhum arquivo encontrado para validar hoje.")
        return

    print("[1/4] Conectando ao banco de dados...")
    params = c.get_connection_params()
    conn = psycopg2.connect(**params)
    cursor = conn.cursor()

    erros = []
    nomes_arquivos = [os.path.basename(x) for x in arquivos_excel]

    # --- 1. Validacao PDV ---
    print("\n[2/4] Validando Tabela PDV (extranet_gi_id_cliente)...")
    db_metrics_pdv = get_database_metrics(cursor, 'rawdata.extranet_gi_id_cliente', nomes_arquivos)

    for file_path in arquivos_excel:
        nome_arquivo = os.path.basename(file_path)
        
        try:
            # PDV geralmente é obrigatório, mantemos a leitura direta ou podemos proteger tb
            xls = pd.ExcelFile(file_path)
            
            if 'PDV' not in xls.sheet_names:
                erros.append(f"[PDV] CRÍTICO: Aba 'PDV' não encontrada em {nome_arquivo}")
                continue
                
            df = pd.read_excel(xls, sheet_name='PDV', header=[0,1])
            df.columns = ['_'.join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
            
            col_alvo = 'TOTAL BOLETOS_PERÍODO ATUAL'
            
            if col_alvo not in df.columns:
                erros.append(f"[PDV] Coluna '{col_alvo}' nao encontrada no arquivo {nome_arquivo}")
                continue

            soma_origem = int(df[col_alvo].sum())
            count_origem = len(df)

            dados_db = db_metrics_pdv.get(nome_arquivo, {'soma': 0, 'count': 0})
            soma_destino = int(dados_db['soma'])
            count_destino = int(dados_db['count'])

            if soma_origem != soma_destino:
                erros.append(f"[PDV] Divergencia SOMA em {nome_arquivo}: Excel={soma_origem} vs Banco={soma_destino}")
            
            if count_origem != count_destino:
                erros.append(f"[PDV] Divergencia LINHAS em {nome_arquivo}: Excel={count_origem} vs Banco={count_destino}")

        except Exception as e:
            erros.append(f"[PDV] Erro ao ler arquivo {nome_arquivo}: {str(e)}")

    # --- 2. Validacao CONSULTOR (COM TRATAMENTO DE ABA INEXISTENTE) ---
    print("\n[3/4] Validando Tabela CONSULTOR (extranet_gi_id_cliente_consultor)...")
    db_metrics_cons = get_database_metrics(cursor, 'rawdata.extranet_gi_id_cliente_consultor', nomes_arquivos)

    for file_path in arquivos_excel:
        nome_arquivo = os.path.basename(file_path)
        
        try:
            # Abre o arquivo sem ler os dados para checar as abas
            xls = pd.ExcelFile(file_path)
            
            soma_origem = 0
            count_origem = 0
            
            # Lógica Condicional: Se tem aba, lê os dados. Se não tem, mantém 0.
            if 'CONSULTOR' in xls.sheet_names:
                df = pd.read_excel(xls, sheet_name='CONSULTOR')
                col_alvo = 'TOTAL BOLETOS'
                
                if col_alvo in df.columns:
                    soma_origem = int(df[col_alvo].sum())
                    count_origem = len(df)
                else:
                    erros.append(f"[CONSULTOR] Coluna '{col_alvo}' nao encontrada em {nome_arquivo}")
                    # Continua para comparar (talvez tenha dados no banco e dê erro de divergencia)
            else:
                print(f" - Aviso: Arquivo {nome_arquivo} sem aba CONSULTOR. Assumindo 0 registros.")

            # Métricas Destino
            dados_db = db_metrics_cons.get(nome_arquivo, {'soma': 0, 'count': 0})
            soma_destino = int(dados_db['soma'])
            count_destino = int(dados_db['count'])

            # Comparação
            if soma_origem != soma_destino:
                erros.append(f"[CONSULTOR] Divergencia SOMA em {nome_arquivo}: Excel={soma_origem} vs Banco={soma_destino}")
            
            if count_origem != count_destino:
                erros.append(f"[CONSULTOR] Divergencia LINHAS em {nome_arquivo}: Excel={count_origem} vs Banco={count_destino}")

        except Exception as e:
            erros.append(f"[CONSULTOR] Erro ao ler arquivo {nome_arquivo}: {str(e)}")

    cursor.close()
    conn.close()

    # --- 3. Veredito Final ---
    print("\n[4/4] Analisando resultados...")
    
    if erros:
        msg_erro = "\n".join(erros)
        print(f"ERRO DE VALIDACAO ENCONTRADO:\n{msg_erro}")
        raise Exception(f"Validacao falhou! Divergencias encontradas:\n{msg_erro}")
    else:
        print("SUCESSO: Todos os arquivos foram validados e estao integros no banco.")

monitoramento_rpa_post.monitorar_rpa(validate, 'bot_id_cliente')