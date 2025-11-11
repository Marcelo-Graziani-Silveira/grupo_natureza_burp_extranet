"""
Carregador de dados de Indicadores de Loja para o banco de dados

Como usar:
    python -m bots.extranet_loja.load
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
    Carrega dados de indicadores de loja (PDV e CONSULTOR) no banco de dados.
    Processa dois arquivos em duas tabelas diferentes.
    """
    
    logger.info("===== INICIANDO CARREGAMENTO: EXTRANET LOJA =====")
    conn = None
    cursor = None
    
    try:
        # Conectando no banco
        params = get_creds_from_json(credfile='connectioneverest.json')
        conn = psycopg2.connect(**params)
        conn.autocommit = True
        cursor = conn.cursor()

        # Setando caminho com os arquivos tratados
        path = setup_download_paths(
            subdirname='extranet_loja',
            extradirs=['tratado_consultor', 'tratado_pdv']
        )

        dt_carga_agora = datetime.now()

        # ===== CARREGAR DADOS PDV =====
        logger.info("\n--- Carregando dados de PDV ---")
        files_pdv = list_file_today(path['tratado_pdv'])
        
        if not files_pdv:
            logger.warning("Nenhum arquivo PDV encontrado para processar hoje.")
        else:
            logger.info(f"Arquivos PDV encontrados: {len(files_pdv)}")
            for f in files_pdv:
                logger.info(f"  - {os.path.basename(f)}")
        
        for file in files_pdv:
            nome_arquivo = os.path.basename(file)
            nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")
            nome_tabela = 'extranet_gi_mobshop'  # Tabela para PDV

            logger.info(f"  Processando arquivo PDV: {nome_arquivo}")

            sql_delete = f"DELETE FROM {nome_tabela} WHERE arquivo_origem = '{nome_arquivo_xlsx}'"
            cursor.execute(sql_delete)
            logger.info(f"    Linhas deletadas para {nome_arquivo}: {cursor.rowcount}")

            with open(file, 'r', encoding='utf-8') as f:
                header = f.readline().strip()
            colunas = header.replace(';', ',')

            copy_sql = f"""
                COPY {nome_tabela} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """
            try:
                with open(file, 'r', encoding='utf-8') as f_csv:
                    cursor.copy_expert(sql=copy_sql, file=f_csv)
                
                # Contar linhas inseridas
                sql_count = f"SELECT COUNT(*) FROM {nome_tabela} WHERE arquivo_origem = '{nome_arquivo_xlsx}'"
                cursor.execute(sql_count)
                linhas_inseridas = cursor.fetchone()[0]
                logger.info(f"    ✅ {linhas_inseridas} linhas PDV inseridas com sucesso.")

                # Atualizar dt_carga
                sql_update = f"""
                    UPDATE {nome_tabela}
                    SET dt_carga = %s
                    WHERE arquivo_origem = %s
                """
                cursor.execute(sql_update, (dt_carga_agora, nome_arquivo_xlsx))
                logger.info(f"    dt_carga PDV atualizada para {dt_carga_agora} para {cursor.rowcount} linhas.")

            except psycopg2.errors.DataError as e:
                logger.error(f"    ❌ ERRO DE TIPO DE DADO no PDV para {nome_arquivo}: {str(e)}")
                conn.rollback()
                raise
            except Exception as e:
                logger.error(f"    ❌ Erro ao processar arquivo PDV {nome_arquivo}: {str(e)}")
                conn.rollback()
                raise

        # ===== CARREGAR DADOS CONSULTOR =====
        logger.info("\n--- Carregando dados de CONSULTOR ---")
        files_consultor = list_file_today(path['tratado_consultor'])
        
        if not files_consultor:
            logger.warning("Nenhum arquivo CONSULTOR encontrado para processar hoje.")
        else:
            logger.info(f"Arquivos CONSULTOR encontrados: {len(files_consultor)}")
            for f in files_consultor:
                logger.info(f"  - {os.path.basename(f)}")

        for file in files_consultor:
            nome_arquivo = os.path.basename(file)
            nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")
            nome_tabela = 'extranet_gi_mobshop_consultor'  # Tabela para CONSULTOR

            logger.info(f"  Processando arquivo CONSULTOR: {nome_arquivo}")

            sql_delete = f"DELETE FROM {nome_tabela} WHERE arquivo_origem = '{nome_arquivo_xlsx}'"
            cursor.execute(sql_delete)
            logger.info(f"    Linhas deletadas para {nome_arquivo}: {cursor.rowcount}")

            with open(file, 'r', encoding='utf-8') as f:
                header = f.readline().strip()
            colunas = header.replace(';', ',')

            copy_sql = f"""
                COPY {nome_tabela} ({colunas})
                FROM stdin WITH CSV HEADER DELIMITER as ';'
                """
            try:
                with open(file, 'r', encoding='utf-8') as f_csv:
                    cursor.copy_expert(sql=copy_sql, file=f_csv)
                
                # Contar linhas inseridas
                sql_count = f"SELECT COUNT(*) FROM {nome_tabela} WHERE arquivo_origem = '{nome_arquivo_xlsx}'"
                cursor.execute(sql_count)
                linhas_inseridas = cursor.fetchone()[0]
                logger.info(f"    ✅ {linhas_inseridas} linhas CONSULTOR inseridas com sucesso.")

                # Atualizar dt_carga
                sql_update = f"""
                    UPDATE {nome_tabela}
                    SET dt_carga = %s
                    WHERE arquivo_origem = %s
                """
                cursor.execute(sql_update, (dt_carga_agora, nome_arquivo_xlsx))
                logger.info(f"    dt_carga CONSULTOR atualizada para {dt_carga_agora} para {cursor.rowcount} linhas.")

            except psycopg2.errors.DataError as e:
                logger.error(f"    ❌ ERRO DE TIPO DE DADO no CONSULTOR para {nome_arquivo}: {str(e)}")
                conn.rollback()
                raise
            except Exception as e:
                logger.error(f"    ❌ Erro ao processar arquivo CONSULTOR {nome_arquivo}: {str(e)}")
                conn.rollback()
                raise

    except Exception as e:
        logger.error(f"Ocorreu um erro geral no carregamento: {str(e)}")
        if conn:
            conn.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        logger.info("===== CARREGAMENTO FINALIZADO =====")

if __name__ == "__main__":
    load()
