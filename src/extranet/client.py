"""
Cliente principal do Extranet - Interface simples e unificada
"""
import os
from pathlib import Path
from typing import Dict, Any
from extranet.authenticator import Authenticator
from extranet.endpoints import Endpoint
from utils.path import generate_unique_filename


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

    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        """
        Realiza autenticação no sistema

        Args:
            username: Nome de usuário
            password: Senha

        Returns:
            Dict: Dados do token de acesso
        """
        self._authenticator = Authenticator()

        print("Autenticando...")
        self._token_data, self._session = self._authenticator.authenticate(username, password)

        print(f"Autenticação bem-sucedida! Token expira em: {self._token_data.get('expires_in', 'N/A')}s")

        return self._token_data

    def fetch_download_url(self, endpoint: Endpoint) -> str:
        """Obtém URL de download dos indicadores"""
        if not self._session or not self._token_data:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        access_token = str(self._token_data.get('access_token'))

        url = endpoint.get_url()
        headers = endpoint.get_headers(access_token)

        response = self._session.get(url=url, headers=headers, params=endpoint.params)

        if response.status_code != 200:
            raise Exception(f"Falha na requisição: {response.status_code}")

        return response.json()['data']

    def download_file(self, url: str, filepath: Path):
        """
        Faz download de um arquivo

        Args:
            url: URL do arquivo
            save_path: Caminho para salvar o arquivo
        """
        if not self._session:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        response = self._session.get(url)
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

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
        if not self._authenticator:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        # Fazer download
        print(f"Fazendo download de {endpoint.label}...")

        # Obter URL de download
        download_url = self.fetch_download_url(endpoint)

        # Garantir que o diretório existe
        os.makedirs(savepath, exist_ok=True)
        filename = generate_unique_filename(basename=endpoint.label)
        filepath = savepath/filename

        # Fazer download
        self.download_file(download_url, filepath)

        # Verificar se o arquivo foi baixado corretamente
        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            print(f"Download concluído com sucesso!")
            print(f"   Arquivo salvo em: {filepath}")
            print(f"   Tamanho do arquivo: {os.path.getsize(filepath)} bytes")
        else:
            print("Erro: Arquivo não foi baixado corretamente")
