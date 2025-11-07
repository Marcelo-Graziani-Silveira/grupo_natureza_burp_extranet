"""
Carregador de dados do Programa de Fidelidade para o banco de dados

Como usar:
    python -m bots.extranet_fidelidade.load
"""

from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
from utils.path import get_creds_from_json
from utils.logger import setup_logger
import psycopg2
import os
from datetime import datetime

logger = setup_logger(__name__)

def load():
    """
    Carrega dados de fidelidade (PDV e CONSULTOR) no banco de dados.
    Processa dois arquivos em duas tabelas diferentes.
    """
    
    # Conectando no banco
    params = get_creds_from_json(credfile='connectioneverest.json')
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    # Setando caminho com os arquivos nao tratados e tratados
    path = setup_download_paths(
        subdirname='extranet_fidelidade',
        extradirs=['tratado_consultor', 'tratado_pdv']
    )

    # Data/hora atual do carregamento
    dt_carga_agora = datetime.now()

    logger.info("===== INICIANDO CARREGAMENTO =====")

    # ===== CARREGAMENTO PDV =====
    logger.info("\n>>> Processando tabela: BOLETOS FIDELIDADE (PDV)")
    
    try:
        # Listando arquivos tratados para serem inseridos no banco
        files_pdv = list_file_today(path['tratado_pdv'])
        
        logger.info(f"Arquivos PDV encontrados: {len(files_pdv)}")
        for f in files_pdv:
            logger.info(f"  - {os.path.basename(f)}")

        # Nome da tabela onde os dados serão inseridos
        nome_tabela_pdv = 'extranet_gi_boletos_fidelidade'

        for file in files_pdv:
            
            # Nome do arquivo que sera inserido na tabela
            nome_arquivo = os.path.basename(file)
            nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")
            
            logger.info(f"  Processando arquivo: {nome_arquivo}")
            
            # SQL para deletar da tabela baseado no nome do arquivo
            sql_delete = f"DELETE FROM {nome_tabela_pdv} WHERE arquivo_origem = '{nome_arquivo_xlsx}'"
            
            # Executando delete
            cursor.execute(sql_delete)
            linhas_deletadas = cursor.rowcount
            logger.info(f"    Linhas deletadas: {linhas_deletadas}")
            
            # Lendo header do csv para pegar nome colunas
            with open(file, 'r', encoding='utf-8') as f:
                header = f.readline().strip()
            
            colunas = header.replace(';', ',')
            logger.info(f"    Header: {header}")
            
            # Comando SQL COPY para inserir dados do arquivo CSV na tabela
            copy_sql = f"""
                COPY {nome_tabela_pdv} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """
            
            with open(file, 'r', encoding='utf-8') as f:
                cursor.copy_expert(sql=copy_sql, file=f)
            
            logger.info(f"    ✅ Dados inseridos com sucesso")
            
            # Atualizar dt_carga com data/hora atual do carregamento
            sql_update = f"""
                UPDATE {nome_tabela_pdv} 
                SET dt_carga = %s 
                WHERE arquivo_origem = %s
            """
            cursor.execute(sql_update, (dt_carga_agora, nome_arquivo_xlsx))
            linhas_atualizadas = cursor.rowcount
            logger.info(f"    dt_carga atualizada: {linhas_atualizadas} linhas")

    except Exception as e:
        logger.error(f"❌ Erro ao processar PDV: {str(e)}")
        conn.rollback()
        raise

    # ===== CARREGAMENTO CONSULTOR =====
    logger.info("\n>>> Processando tabela: BOLETOS FIDELIDADE CONSULTOR")
    
    try:
        # Listando arquivos tratados para serem inseridos no banco
        files_consultor = list_file_today(path['tratado_consultor'])
        
        logger.info(f"Arquivos CONSULTOR encontrados: {len(files_consultor)}")
        for f in files_consultor:
            logger.info(f"  - {os.path.basename(f)}")

        # Nome da tabela onde os dados serão inseridos
        nome_tabela_consultor = 'extranet_gi_boletos_fidelidade_consultor'

        for file in files_consultor:
            
            # Nome do arquivo que sera inserido na tabela
            nome_arquivo = os.path.basename(file)
            nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")
            
            logger.info(f"  Processando arquivo: {nome_arquivo}")
            
            # SQL para deletar da tabela baseado no nome do arquivo
            sql_delete = f"DELETE FROM {nome_tabela_consultor} WHERE arquivo_origem = '{nome_arquivo_xlsx}'"
            
            # Executando delete
            cursor.execute(sql_delete)
            linhas_deletadas = cursor.rowcount
            logger.info(f"    Linhas deletadas: {linhas_deletadas}")
            
            # Lendo header do csv para pegar nome colunas
            with open(file, 'r', encoding='utf-8') as f:
                header = f.readline().strip()
            
            colunas = header.replace(';', ',')
            logger.info(f"    Header: {header}")
            
            # Comando SQL COPY para inserir dados do arquivo CSV na tabela
            copy_sql = f"""
                COPY {nome_tabela_consultor} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """
            
            with open(file, 'r', encoding='utf-8') as f:
                cursor.copy_expert(sql=copy_sql, file=f)
            
            logger.info(f"    ✅ Dados inseridos com sucesso")
            
            # Atualizar dt_carga com data/hora atual do carregamento
            sql_update = f"""
                UPDATE {nome_tabela_consultor} 
                SET dt_carga = %s 
                WHERE arquivo_origem = %s
            """
            cursor.execute(sql_update, (dt_carga_agora, nome_arquivo_xlsx))
            linhas_atualizadas = cursor.rowcount
            logger.info(f"    dt_carga atualizada: {linhas_atualizadas} linhas")

    except Exception as e:
        logger.error(f"❌ Erro ao processar CONSULTOR: {str(e)}")
        conn.rollback()
        raise

    # Feche o cursor e a conexão
    cursor.close()
    conn.close()
    
    logger.info("\n===== CARREGAMENTO FINALIZADO COM SUCESSO =====")

# Extranet Fidelidade
if __name__ == "__main__":
    load()
