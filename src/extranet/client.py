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
    Cliente unificado para integração com o sistema Extranet

    Combina funcionalidades de autenticação e acesso à API em uma interface simplificada
    """

    def __init__(self):
        self._authenticator = None
        self._session = None
        self._token_data = None
        logger.debug("ExtranetClient inicializado")

    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        """
        Realiza a autenticação no sistema Extranet

        Args:
            username: Nome de usuário para login
            password: Senha do usuário

        Returns:
            Dict: Dicionário contendo os dados do token de acesso (access_token, refresh_token, etc)

        Raises:
            Exception: Caso a autenticação falhe
        """
        logger.info("Iniciando processo de autenticação")
        self._authenticator = Authenticator()

        try:
            self._token_data, self._session = self._authenticator.authenticate(username, password)
            logger.info(
                "Autenticação bem-sucedida! Token expira em: %ss", 
                self._token_data.get('expires_in', 'N/A')
            )
            return self._token_data
        except Exception as e:
            logger.exception("Falha na autenticação: %s", e)
            raise

    def fetch_download_url(self, endpoint: Endpoint) -> str:
        """
        Obtém a URL para download dos dados de um endpoint específico

        Args:
            endpoint: Objeto Endpoint configurado para o recurso desejado

        Returns:
            str: URL para download dos dados

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro na requisição
        """
        logger.debug("Obtendo URL de download para endpoint: %s", endpoint.label)
        if not self._session or not self._token_data:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        access_token = str(self._token_data.get('access_token'))

        url = endpoint.get_url()
        headers = endpoint.get_headers(access_token)

        response = self._session.get(url=url, headers=headers, params=endpoint.params)
        logger.debug("Tentamos obter o AWS S3 Bucket a partir de: %s", response.request.url)

        if response.status_code != 200:
            logger.error(
                "Requisição à API falhou: %s - %s", 
                response.status_code, 
                response.text[:100]  # Log apenas dos primeiros 100 caracteres
            )
            raise Exception(f"Requisição à API falhou: {response.status_code}")

        logger.debug("URL de download obtida com sucesso")
        return endpoint.json_get_method(response.json())

    def download_file(self, url: str, filepath: Path) -> None:
        """
        Realiza o download de um arquivo e salva localmente

        Args:
            url: URL completa para download do arquivo
            filepath: Caminho completo (com nome do arquivo) onde será salvo

        Raises:
            Exception: Se o cliente não estiver autenticado
        """
        logger.info("Fazendo download do arquivo: %s", url)
        if not self._session:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        response = self._session.get(url)
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        logger.debug("Arquivo salvo com sucesso em: %s", filepath)

    def download_from_endpoint(self, endpoint: Endpoint, savepath: Path) -> None:
        """
        Fluxo completo para download de dados de um endpoint

        Args:
            endpoint: Endpoint configurado com os parâmetros necessários
            savepath: Diretório onde o arquivo será salvo

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro no download
        """
        logger.info("Iniciando download de dados para: %s", endpoint.label)
        if not self._authenticator:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        # Obter URL de download
        download_url = self.fetch_download_url(endpoint)

        # Garantir que o diretório existe
        os.makedirs(savepath, exist_ok=True)
        if endpoint.filename:
            filename = endpoint.filename
        else:
            filename = generate_unique_filename(basename=endpoint.label)
        filepath = savepath/filename

        # Executar download
        self.download_file(download_url, filepath)

        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            logger.info(
                "Download concluído - Tamanho: %s bytes - Caminho: %s",
                os.path.getsize(filepath),
                filepath
            )
        else:
            logger.error("Falha no download do arquivo - Caminho: %s", filepath)
