"""
Exemplo real de uso do sistema Extranet refatorado
Baseado no bot loja_digital/extract.py mas usando a nova arquitetura
"""
from typing import List
from pathlib import Path
from extranet.client import ExtranetClient
from extranet.endpoints import Endpoint
from utils.path import get_login_from_json, get_credentials_path
from utils.logger import setup_logger
logger = setup_logger(__name__)


def download(endpoints: List[Endpoint], savepath: Path, credfile: str = 'login_extranet.json') -> None:
    logger.info("=== Starting Extranet Download ===")
    logger.debug("Using save path: %s", savepath)
    try:
        logger.info("Obtendo credenciais a partir de %s...", get_credentials_path() / credfile)
        creds = get_login_from_json(credfile=credfile)
        logger.info(f"Usuário: {creds['user']}")

        logger.info("Autenticando no Extranet...")
        client = ExtranetClient()
        client.authenticate(creds['user'], creds['password'])

        for endpoint in endpoints:
            logger.info("Fazendo download pelo endpoint %s...", endpoint.label)
            client.download_from_endpoint(endpoint=endpoint, savepath=savepath)

    except FileNotFoundError as e:
        logger.error("Configuration error: %s", e)
    except Exception as e:
        logger.exception("Runtime error occurred: %s", e)
