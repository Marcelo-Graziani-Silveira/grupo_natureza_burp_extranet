"""
Transformador de dados da Extranet Loja Digital

Este script realiza a transformação de dados de performance da loja digital extraídos da extranet.
Os dados são processados para ambas as origens (ACTIVE e RECEPTIVE) e salvos em formato CSV.

Como usar:
    python -m bots.loja_digital.transform
"""

from utils.file_interactions import list_file_today
from utils.path import setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
from utils.logger import setup_logger
import pandas as pd
import os
import re
import warnings
from datetime import datetime

# Suprimir warnings desnecessários
warnings.filterwarnings("ignore")


def extranet_loja_digital_transform():
    """
    Transforma dados de performance da loja digital da extranet do Grupo Boticário.
    """
    # Configurar logger
    logger = setup_logger('loja_digital_transform')
    
    try:
        logger.info("Iniciando transformação de dados: loja_digital")
        
        # Configurar caminhos de download
        path = setup_download_paths(subdirname='extranet_loja_digital')
        
        # Arquivos para tratar - pegar todos os arquivos de hoje
        todos_arquivos = list_file_today(path['rawdata'])
        
        # Filtrar por origem
        arquivo_xlsx_active = [f for f in todos_arquivos if 'active' in f.lower()]
        arquivo_xlsx_receptive = [f for f in todos_arquivos if 'receptive' in f.lower()]
        
        if not arquivo_xlsx_active and not arquivo_xlsx_receptive:
            logger.warning("Nenhum arquivo encontrado para processar hoje")
            return
            
        logger.info(f"Encontrados {len(arquivo_xlsx_active)} arquivos ACTIVE e {len(arquivo_xlsx_receptive)} arquivos RECEPTIVE")

        # Dicionário de tipos de dados por coluna
        dicionario_dtype = {
            'data': 'timestamp',
            'origem': 'str',
            'cod_pdv': 'str',
            'clientes_encaminhados': 'int64',
            'clientes_atendidos': 'int64',
            'tme_ajustado': 'str',
            'clientes_convertidos': 'int64',
            'percentual_conversao': 'float64',
            'receita_reais': 'float64',
            'boleto_medio_reais': 'float64',
            'arquivo_origem': 'str',
            'dt_carga': 'timestamp'
        }

        # Mapeamento das colunas
        mapeamento = {
            'PDV': 'cod_pdv',
            'CLIENTES ENCAMINHADOS': 'clientes_encaminhados',
            'CLIENTES ATENDIDOS': 'clientes_atendidos',
            'TME AJUSTADO': 'tme_ajustado',
            'CLIENTES CONVERTIDOS': 'clientes_convertidos',
            '% CONVERSÃO': 'percentual_conversao',
            'RECEITA (R$)': 'receita_reais',
            'BOLETO MEDIO (R$)': 'boleto_medio_reais'
        }

        # Função para tratar os arquivos xlsx e salvar em csv de origem active
        for file in arquivo_xlsx_active:
            try:
                logger.info(f"Processando arquivo ACTIVE: {os.path.basename(file)}")
                
                df = pd.read_excel(file, sheet_name='PDV', skiprows=[1])
                df_filtros = pd.read_excel(file, sheet_name='FILTROS')
                match = re.search(r'\d{2}/\d{2}/\d{4}', df_filtros['SELEÇÃO'][1])
                
                if not match:
                    logger.warning(f"Data não encontrada nos filtros do arquivo: {file}")
                    continue
                    
                nome = os.path.basename(file)
                primeira_data = match.group(0)
                data_formatada = datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
                
                df = df.rename(columns={k: v for k, v in mapeamento.items() if k in df.columns})
                df['data'] = data_formatada
                df['arquivo_origem'] = nome
                df['dt_carga'] = datetime.now()
                df['origem'] = 'ativo'
                
                # Selecionar apenas colunas definidas
                colunas_existentes = [col for col in dicionario_dtype.keys() if col in df.columns]
                df = df[colunas_existentes]
                
                df_tratado = normalize_dataframe(df)
                df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype)
                df_tratado.to_csv(os.path.join(path['tratado'], nome.replace(".xlsx", ".csv")), sep=';', index=False, encoding='utf-8')
                
                logger.info(f"Arquivo ACTIVE processado com sucesso: {nome}")
                
            except Exception as e:
                logger.error(f"Erro ao processar arquivo ACTIVE {file}: {str(e)}")
                continue

        # Função para tratar os arquivos xlsx e salvar em csv de origem receptive
        for file in arquivo_xlsx_receptive:
            try:
                logger.info(f"Processando arquivo RECEPTIVE: {os.path.basename(file)}")
                
                df = pd.read_excel(file, sheet_name='PDV', skiprows=[1])
                df_filtros = pd.read_excel(file, sheet_name='FILTROS')
                match = re.search(r'\d{2}/\d{2}/\d{4}', df_filtros['SELEÇÃO'][1])
                
                if not match:
                    logger.warning(f"Data não encontrada nos filtros do arquivo: {file}")
                    continue
                    
                nome = os.path.basename(file)
                primeira_data = match.group(0)
                data_formatada = datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
                
                df = df.rename(columns={k: v for k, v in mapeamento.items() if k in df.columns})
                df['data'] = data_formatada
                df['arquivo_origem'] = nome
                df['dt_carga'] = datetime.now()
                df['origem'] = 'receptivo'
                
                # Selecionar apenas colunas definidas
                colunas_existentes = [col for col in dicionario_dtype.keys() if col in df.columns]
                df = df[colunas_existentes]
                
                df_tratado = normalize_dataframe(df)
                df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype)
                df_tratado.to_csv(os.path.join(path['tratado'], nome.replace(".xlsx", ".csv")), sep=';', index=False, encoding='utf-8')
                
                logger.info(f"Arquivo RECEPTIVE processado com sucesso: {nome}")
                
            except Exception as e:
                logger.error(f"Erro ao processar arquivo RECEPTIVE {file}: {str(e)}")
                continue

        logger.info("Transformação concluída com sucesso")
        
    except Exception as e:
        logger.error(f"Erro geral na transformação: {str(e)}")
        raise

def transform():
    """Alias para compatibilidade com padrão ETL"""
    return extranet_loja_digital_transform()

if __name__ == "__main__":
    transform()