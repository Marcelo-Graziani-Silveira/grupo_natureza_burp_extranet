from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
from utils.path import get_creds_from_json
from utils.logger import setup_logger
import psycopg2 
import os
from datetime import datetime

logger = setup_logger(__name__)

def load():
    #Conectando no banco
    params = get_creds_from_json(credfile='connectioneverest.json')
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    #Setando caminho com os arquivos nao tratados e tratados
    path = setup_download_paths(subdirname='extranet_loja_digital')

    #Listando arquivos tratados para serem inseridos no banco
    files = list_file_today(path['tratado'])
    
    logger.info(f"===== INICIANDO CARREGAMENTO =====")
    logger.info(f"Diretório tratado: {path['tratado']}")
    logger.info(f"Arquivos encontrados: {len(files)}")
    for f in files:
        tamanho = os.path.getsize(f)
        logger.info(f"  - {os.path.basename(f)} ({tamanho} bytes)")

    if len(files) == 0:
        logger.warning("NENHUM ARQUIVO ENCONTRADO PARA PROCESSAR!")
        cursor.close()
        conn.close()
        return

    # Nome da tabela onde os dados serão inseridos
    nome_tabela = 'extranet_gi_loja_digital'
    
    # Data/hora atual do carregamento
    dt_carga_agora = datetime.now()

    for file in files:
        
        # Nome do arquivo que sera inserido na tabela
        nome_arquivo = os.path.basename(file)
        
        logger.info(f"\n>>> Processando arquivo: {nome_arquivo}")
        
        #SQL para deletar da tabela baseado no nome do arquivo
        nome_arquivo_xlsx = nome_arquivo.replace('.csv', '.xlsx')
        sql_delete = f"DELETE FROM {nome_tabela} WHERE arquivo_origem = '{nome_arquivo_xlsx}'"
        
        try:
            #Executando delete
            cursor.execute(sql_delete)
            linhas_deletadas = cursor.rowcount
            logger.info(f"    Linhas deletadas: {linhas_deletadas}")
            
            #Lendo header do csv para pegar nome colunas
            with open(file, 'r', encoding='utf-8') as f:
                header = f.readline().strip()
            
            logger.info(f"    Header CSV: {header}")
            colunas = header.replace(';', ',')
            logger.info(f"    Colunas para COPY: {colunas}")
            
            # Comando SQL COPY para inserir dados do arquivo CSV na tabela
            copy_sql = f"""
                COPY {nome_tabela} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """
            
            logger.info(f"    Executando COPY...")
            with open(file, 'r', encoding='utf-8') as f:
                # Ler primeiras linhas para debug
                primeira_linha = f.readline()
                segunda_linha = f.readline()
                f.seek(0)  # Voltar ao início
                
                logger.info(f"    Primeira linha: {primeira_linha[:100]}")
                logger.info(f"    Segunda linha: {segunda_linha[:100]}")
                
                cursor.copy_expert(sql=copy_sql, file=f)
            
            # Contar linhas inseridas
            sql_count = f"SELECT COUNT(*) FROM {nome_tabela} WHERE arquivo_origem = '{nome_arquivo_xlsx}'"
            cursor.execute(sql_count)
            linhas_inseridas = cursor.fetchone()[0]
            logger.info(f"    ✅ Linhas inseridas com sucesso: {linhas_inseridas}")
            
            # Atualizar dt_carga com data/hora atual do carregamento
            sql_update = f"""
                UPDATE {nome_tabela} 
                SET dt_carga = %s 
                WHERE arquivo_origem = %s
            """
            cursor.execute(sql_update, (dt_carga_agora, nome_arquivo_xlsx))
            linhas_atualizadas = cursor.rowcount
            logger.info(f"    Linhas com dt_carga atualizada: {linhas_atualizadas}")
        
        except psycopg2.errors.DataError as e:
            logger.error(f"    ❌ ERRO DE TIPO DE DADO: {str(e)}")
            logger.error(f"       Verifique se os tipos das colunas do CSV correspondem aos da tabela")
            conn.rollback()
            raise
        
        except Exception as e:
            logger.error(f"    ❌ Erro ao processar arquivo {nome_arquivo}: {str(e)}")
            logger.error(f"       Tipo de erro: {type(e).__name__}")
            conn.rollback()
            raise

    # Feche o cursor e a conexão
    cursor.close()
    conn.close()
    logger.info(f"\n===== CARREGAMENTO FINALIZADO COM SUCESSO =====")

# Loja Digital
if __name__ == "__main__":
    load()
