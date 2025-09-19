from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
from utils.path import get_creds_from_json
from utils.logger import setup_logger
#from _Modulo_natureza import monitoramento_rpa_post
import psycopg2 
import os
import warnings

# Suprimir warnings desnecessários
warnings.filterwarnings("ignore")

def extranet_omni_load():
    """
    Carrega dados transformados do omni_quality no banco de dados
    """
    # Configurar logger
    logger = setup_logger('omni_quality_load')
    
    try:
        # Conectando no banco
        logger.info("Conectando ao banco de dados...")
        params = get_creds_from_json(credfile='connectioneverest.json')
        conn = psycopg2.connect(**params)
        conn.autocommit = True
        cursor = conn.cursor()
        logger.info("Conexão estabelecida com sucesso")
        
        # Setando caminho com os arquivos tratados
        path = setup_download_paths(subdirname='omni_quality')

        # Listando arquivos tratados para serem inseridos no banco
        files = list_file_today(path['tratado'])
        
        if not files:
            logger.warning("Nenhum arquivo encontrado para carregar hoje")
            return
            
        logger.info(f"Encontrados {len(files)} arquivos para carregar")

        # Nome da tabela onde os dados serão inseridos
        nome_tabela = 'extranet_gi_detalhe_pedidos_omni'

        # Processar cada arquivo
        for file in files:
            try:
                # Nome do arquivo que sera inserido na tabela
                nome_arquivo = os.path.basename(file)
                nome_arquivo_xlsx = nome_arquivo.replace(".csv", ".xlsx")
                
                logger.info(f"Processando arquivo: {nome_arquivo}")
                
                # SQL para deletar da tabela baseado no nome do arquivo
                sql_delete = f"DELETE FROM {nome_tabela} WHERE arquivo_origem = %s"
                cursor.execute(sql_delete, (nome_arquivo_xlsx,))
                
                deleted_rows = cursor.rowcount
                logger.info(f"Removidos {deleted_rows} registros existentes para {nome_arquivo_xlsx}")
                
                # Lendo header do csv para pegar nome colunas
                with open(file, 'r', encoding='utf-8') as f:
                    header = f.readline().strip()
                
                colunas = header.replace(';', ',')
                
                # Comando SQL COPY para inserir dados do arquivo CSV na tabela
                copy_sql = f"""
                    COPY {nome_tabela} ({colunas})
                    FROM stdin WITH CSV HEADER DELIMITER as ';'
                    """
                
                # Inserir dados
                with open(file, 'r', encoding='utf-8') as f:
                    cursor.copy_expert(sql=copy_sql, file=f)
                
                # Contar registros inseridos
                cursor.execute(f"SELECT COUNT(*) FROM {nome_tabela} WHERE arquivo_origem = %s", (nome_arquivo_xlsx,))
                inserted_rows = cursor.fetchone()[0]
                logger.info(f"Inseridos {inserted_rows} registros para {nome_arquivo_xlsx}")
                
            except Exception as e:
                logger.error(f"Erro ao processar arquivo {file}: {str(e)}")
                continue

        logger.info("Carregamento concluído com sucesso")
        
    except Exception as e:
        logger.error(f"Erro geral no carregamento: {str(e)}")
        raise
    finally:
        # Fechar conexões
        try:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()
            logger.info("Conexão com banco fechada")
        except:
            pass


def load():
    """Alias para compatibilidade com padrão ETL"""
    return extranet_omni_load()

# Monitoramento
#monitoramento_rpa_post.monitorar_rpa(extranet_omni_load, 'bot_extranet_omni')
if __name__ == "__main__":
    load()