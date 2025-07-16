"""
Rotina de download, que executa a autenticação da Extranet e baixa arquivos dos respectivos endpoints
"""
from typing import List
from extranet.client import ExtranetClient
from extranet.endpoints import Endpoint
from utils.path import get_login_from_json, get_credentials_path, setup_download_paths
from utils.logger import setup_logger
logger = setup_logger(__name__)


def download(endpoints: List[Endpoint], credfile: str = 'login_extranet.json') -> None:
    """
    Executa o fluxo completo de download de dados do Extranet

    Args:
        endpoints: Lista de endpoints configurados para download
        savepath: Diretório onde os arquivos serão salvos
        credfile: Nome do arquivo de credenciais (padrão: 'login_extranet.json')

    Raises:
        FileNotFoundError: Se o arquivo de credenciais não for encontrado
        Exception: Para outros erros durante a execução
    """
    logger.info("=== Iniciando Download do Extranet ===")
    try:
        logger.info("Obtendo credenciais de %s...", get_credentials_path() / credfile)
        creds = get_login_from_json(credfile=credfile)
        logger.info(f"Usuário: {creds['user']}")

        logger.info("Autenticando no Extranet...")
        client = ExtranetClient()
        client.authenticate(creds['user'], creds['password'])

        for endpoint in endpoints:
            rawdata_path = setup_download_paths(subdirname=endpoint.label)['rawdata']
            logger.info("Processando endpoint %s...", endpoint.label)
            logger.debug("Usando diretório de download: %s", rawdata_path)
            client.download_from_endpoint(endpoint=endpoint, savepath=rawdata_path)

    except FileNotFoundError as e:
        logger.error("Erro de configuração: %s", e)
    except Exception as e:
        logger.exception("Ocorreu um erro durante a execução: %s", e)
