from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
from utils.logger import setup_logger
import pandas as pd
import os
import warnings
from datetime import datetime

# Suprimir warnings desnecessários
warnings.filterwarnings("ignore")

def extranet_omni_transform():
    """
    Transforma dados de qualidade omni extraídos da extranet
    """
    # Configurar logger
    logger = setup_logger('omni_quality_transform')
    
    try:
        # Configurar caminhos de download
        path = setup_download_paths(subdirname='omni_quality')
        
        # Arquivos para tratar
        arquivo_xlsx = list_file_today(path['rawdata'])
        
        if not arquivo_xlsx:
            logger.warning("Nenhum arquivo encontrado para processar hoje")
            return
            
        logger.info(f"Encontrados {len(arquivo_xlsx)} arquivos para processar")

        # Dicionário de tipos de dados por coluna
        dicionario_dtype = {
            'pdv': 'str',
            'cod_pedido': 'str',
            'separado_prazo': 'str',
            'data_aprovacao': 'timestamp',
            'data_prometida_consumidor': 'timestamp',
            'data_pronto_retirada': 'timestamp',
            'tempo_medio_separacao': 'str',
            'quebra_estoque': 'str',
            'expirado_nao_retirado': 'str',
            'arquivo_origem': 'str',
            'dt_carga': 'timestamp'
        }

        # Mapeamento de colunas
        mapeamento = {
            'PDV': 'pdv',
            'COD DO PEDIDO': 'cod_pedido',
            'SEPARADO NO PRAZO?': 'separado_prazo',
            'DATA DE APROVAÇÃO': 'data_aprovacao',
            'DATA PROMETIDA AO CONSUMIDOR': 'data_prometida_consumidor',
            'DATA PRONTO PARA RETIRADA': 'data_pronto_retirada',
            'TEMPO MÉDIO DE SEPARAÇÃO': 'tempo_medio_separacao',
            'QUEBRA DE ESTOQUE ': 'quebra_estoque',
            'EXPIRADO NÃO RETIRADO': 'expirado_nao_retirado',
        }

        # Processar cada arquivo
        for file in arquivo_xlsx:
            try:
                logger.info(f"Processando arquivo: {os.path.basename(file)}")
                
                # Ler planilha de detalhamento
                df = pd.read_excel(file, sheet_name='DETALHAMENTO DOS PEDIDOS', header=[1])
                
                # Ler planilha de filtros (se necessário para logs)
                df_filtros = pd.read_excel(file, sheet_name='FILTROS')
                
                # Nome do arquivo
                nome = os.path.basename(file)
                
                # Renomear colunas usando mapeamento
                df = df.rename(columns={k: v for k, v in mapeamento.items() if k in df.columns})
                
                # Adicionar metadados
                df['arquivo_origem'] = nome
                df['dt_carga'] = datetime.now()
                
                # Selecionar apenas colunas definidas no dicionário
                colunas_existentes = [col for col in dicionario_dtype.keys() if col in df.columns]
                df = df[colunas_existentes]
                
                # Aplicar transformações
                df_tratado = normalize_dataframe(df)
                df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype)
                
                # Salvar arquivo tratado
                nome_saida = nome.replace(".xlsx", ".csv")
                caminho_saida = os.path.join(path['tratado'], nome_saida)
                df_tratado.to_csv(caminho_saida, sep=';', index=False, encoding='utf-8')
                
                logger.info(f"Arquivo processado com sucesso: {nome_saida}")
                
            except Exception as e:
                logger.error(f"Erro ao processar arquivo {file}: {str(e)}")
                continue
                
        logger.info("Processamento concluído com sucesso")
        
    except Exception as e:
        logger.error(f"Erro geral no processamento: {str(e)}")
        raise


def transform():
    """Alias para compatibilidade com padrão ETL"""
    return extranet_omni_transform()

# Monitoramento
#monitoramento_rpa_post.monitorar_rpa(extranet_omni_transform, 'bot_extranet_omni')
if __name__ == "__main__":
    transform()