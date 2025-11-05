"""
Transformador de dados do Programa de Fidelidade da Extranet

Este script realiza a transformação de dados de fidelidade extraídos da extranet.
Os dados são processados em duas abas: CONSULTOR e PDV, gerando CSVs separados.

Como usar:
    python -m bots.extranet_fidelidade.transform
"""

from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
from utils.logger import setup_logger
import pandas as pd
import os
import re
from datetime import datetime
import warnings

# Suprimir warnings desnecessários
warnings.filterwarnings("ignore")

logger = setup_logger(__name__)

def extranet_fidelidade_transform():
    """
    Transforma dados de fidelidade da extranet do Grupo Boticário.
    Processa duas abas: CONSULTOR e PDV.
    """
    
    try:
        logger.info("Iniciando transformação de dados: extranet_fidelidade")
        
        # Configurar caminhos de download com pastas separadas
        path = setup_download_paths(
            subdirname='extranet_fidelidade',
            extradirs=['tratado_consultor', 'tratado_pdv']
        )
        
        # Arquivos para tratar - pegar todos os arquivos de hoje
        todos_arquivos = list_file_today(path['rawdata'])
        
        if not todos_arquivos:
            logger.warning("Nenhum arquivo encontrado para processar hoje")
            return
            
        logger.info(f"Encontrados {len(todos_arquivos)} arquivos para processar")

        # Dicionário de tipos para PDV
        dicionario_dtype_pdv = {
            'data': 'timestamp',
            'pdv': 'str',
            'boletos_fidelidade_resgate': 'int64',
            'boletos_fidelidade': 'int64',
            'arquivo_origem': 'str',
            'dt_carga': 'timestamp'
        }

        mapeamento_pdv = {
            'Unnamed: 0_level_0_CP/PDV/CONSULTOR': 'pdv',
            'QTD. DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL': 'boletos_fidelidade_resgate',
            'QTD. DE BOLETO FIDELIDADE_PERÍODO ATUAL': 'boletos_fidelidade',
        }

        # Dicionário de tipos para CONSULTOR
        dicionario_dtype_consultor = {
            'data': 'timestamp',
            'consultor': 'str',
            'boletos_fidelidade_resgate': 'int64',
            'boletos_fidelidade': 'int64',
            'arquivo_origem': 'str',
            'dt_carga': 'timestamp'
        }

        mapeamento_consultor = {
            'Unnamed: 0_level_0_CP/PDV/CONSULTOR': 'consultor',
            'QTD. DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL': 'boletos_fidelidade_resgate',
            'QTD. DE BOLETO FIDELIDADE_PERÍODO ATUAL': 'boletos_fidelidade',
            'QTD DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL': 'boletos_fidelidade_resgate',
            'QTD DE BOLETO FIDELIDADE_PERÍODO ATUAL': 'boletos_fidelidade',
            'EVOLUÇÃO % BOLETO COM RESGATE_Unnamed: 0_level_1': 'consultor'
        }

        # Processar cada arquivo
        for file in todos_arquivos:
            try:
                logger.info(f"Processando arquivo: {os.path.basename(file)}")
                
                nome = os.path.basename(file)
                
                # Extrair data do arquivo de filtros
                df_filtros = pd.read_excel(file, sheet_name='FILTROS')
                match = re.search(r'\d{2}/\d{2}/\d{4}', df_filtros['SELEÇÃO'][1])
                
                if not match:
                    logger.warning(f"Data não encontrada nos filtros do arquivo: {file}")
                    continue
                
                primeira_data = match.group(0)
                data_formatada = datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
                dt_carga = datetime.now()
                
                # ===== PROCESSAR ABA CONSULTOR =====
                try:
                    logger.info(f"  Processando aba CONSULTOR")
                    df = pd.read_excel(file, sheet_name='CONSULTOR', skiprows=[2], header=[0, 1])
                    
                    # Flatten multiindex columns
                    df.columns = ['_'.join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
                    
                    # Renomear colunas
                    df = df.rename(columns={k: v for k, v in mapeamento_consultor.items() if v is not None})
                    
                    # Adicionar metadados
                    df['data'] = data_formatada
                    df['arquivo_origem'] = nome
                    df['dt_carga'] = dt_carga
                    
                    # Selecionar apenas colunas definidas
                    colunas_existentes = [col for col in dicionario_dtype_consultor.keys() if col in df.columns]
                    df = df[colunas_existentes]
                    
                    # Normalizar e converter tipos
                    df_tratado = normalize_dataframe(df)
                    df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype_consultor)
                    
                    # Salvar em CSV
                    csv_name = nome.replace(".xlsx", ".csv")
                    caminho_saida = os.path.join(path['tratado_consultor'], f"{csv_name}")
                    df_tratado.to_csv(caminho_saida, sep=';', index=False, encoding='utf-8')
                    
                    logger.info(f"    ✅ CONSULTOR processado com sucesso")
                    
                except Exception as e:
                    logger.error(f"    ❌ Erro ao processar aba CONSULTOR: {str(e)}")
                    continue
                
                # ===== PROCESSAR ABA PDV =====
                try:
                    logger.info(f"  Processando aba PDV")
                    df = pd.read_excel(file, sheet_name='PDV', skiprows=[2], header=[0, 1])
                    
                    # Flatten multiindex columns
                    df.columns = ['_'.join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
                    
                    # Renomear colunas
                    df = df.rename(columns={k: v for k, v in mapeamento_pdv.items() if v is not None})
                    
                    # Adicionar metadados
                    df['data'] = data_formatada
                    df['arquivo_origem'] = nome
                    df['dt_carga'] = dt_carga
                    
                    # Selecionar apenas colunas definidas
                    colunas_existentes = [col for col in dicionario_dtype_pdv.keys() if col in df.columns]
                    df = df[colunas_existentes]
                    
                    # Normalizar e converter tipos
                    df_tratado = normalize_dataframe(df)
                    df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype_pdv)
                    
                    # Salvar em CSV
                    csv_name = nome.replace(".xlsx", ".csv")
                    caminho_saida = os.path.join(path['tratado_pdv'], f"{csv_name}")
                    df_tratado.to_csv(caminho_saida, sep=';', index=False, encoding='utf-8')
                    
                    logger.info(f"    ✅ PDV processado com sucesso")
                    
                except Exception as e:
                    logger.error(f"    ❌ Erro ao processar aba PDV: {str(e)}")
                    continue
                
            except Exception as e:
                logger.error(f"Erro ao processar arquivo {file}: {str(e)}")
                continue
        
        logger.info("Transformação concluída com sucesso")
        
    except Exception as e:
        logger.error(f"Erro geral na transformação: {str(e)}")
        raise

if __name__ == "__main__":
    extranet_fidelidade_transform()