"""
Cliente principal do Extranet - Interface simples e unificada
"""
import os
from pathlib import Path
from typing import Dict, Any
from extranet.authenticator import Authenticator
from extranet.endpoints import Endpoint
from utils.path import generate_unique_filename

from utils.logger import setup_logger
logger = setup_logger(__name__)


class ExtranetClient:
    """
    Cliente principal do Extranet que combina autenticação e API

    Exemplo de uso:
        client = ExtranetClient()
        client.authenticate("usuario", "senha")
        client.download_performance_indicators("./downloads/")
    """

    def __init__(self):
        self._authenticator = None
        self._session = None
        self._token_data = None
        logger.debug("ExtranetClient initialized")

    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        """
        Realiza autenticação no sistema

        Args:
            username: Nome de usuário
            password: Senha

        Returns:
            Dict: Dados do token de acesso
        """
        logger.info("Starting authentication process")
        self._authenticator = Authenticator()

        try:
            self._token_data, self._session = self._authenticator.authenticate(username, password)
            logger.info(
                "Authentication successful! Token expires in: %ss", 
                self._token_data.get('expires_in', 'N/A')
            )
            return self._token_data
        except Exception as e:
            logger.exception("Authentication failed: %s", e)
            raise

    def fetch_download_url(self, endpoint: Endpoint) -> str:
        """Obtém URL de download dos indicadores"""
        logger.debug("Fetching download URL for endpoint: %s", endpoint.label)
        if not self._session or not self._token_data:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        access_token = str(self._token_data.get('access_token'))

        url = endpoint.get_url()
        headers = endpoint.get_headers(access_token)

        response = self._session.get(url=url, headers=headers, params=endpoint.params)

        if response.status_code != 200:
            logger.error(
                "API request failed: %s - %s", 
                response.status_code, 
                response.text[:100]  # Log first 100 chars only
            )
            raise Exception(f"API request failed: {response.status_code}")
        
        logger.debug("Successfully retrieved download URL")
        return response.json()['data']

    def download_file(self, url: str, filepath: Path):
        """
        Faz download de um arquivo

        Args:
            url: URL do arquivo
            save_path: Caminho para salvar o arquivo
        """
        logger.info("Downloading file from: %s", url)
        if not self._session:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        response = self._session.get(url)
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        logger.debug("File downloaded successfully to: %s", filepath)

    def download_from_endpoint(self, endpoint: Endpoint, savepath: Path):
        """
        Faz download dos indicadores de performance

        Args:
            save_directory: Diretório para salvar o arquivo
            filename: Nome do arquivo
            **params: Parâmetros customizados para a API

        Returns:
            str: Caminho completo do arquivo salvo
        """
        logger.info("Downloading %s data", endpoint.label)
        if not self._authenticator:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        # Obter URL de download
        download_url = self.fetch_download_url(endpoint)

        # Garantir que o diretório existe
        os.makedirs(savepath, exist_ok=True)
        filename = generate_unique_filename(basename=endpoint.label)
        filepath = savepath/filename

        # Fazer download
        self.download_file(download_url, filepath)

        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            logger.info(
                "Download completed - Size: %s bytes - Path: %s",
                os.path.getsize(filepath),
                filepath
            )
        else:
            logger.error("File download failed - Path: %s", filepath)
