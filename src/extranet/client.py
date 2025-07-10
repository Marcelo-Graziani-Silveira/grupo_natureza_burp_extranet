"""
Cliente principal do Extranet - Interface simples e unificada
"""
from typing import Dict, Any

from .authenticator import Authenticator
from .api_client import APIClient
from .utils import ensure_directory, get_save_path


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
        self._api_client = None
        self._token_data = None
        self._session = None
    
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
        self._token_data, self._session = self._authenticator.authenticate(username, password)
        
        # Inicializar cliente API
        access_token = self._token_data['access_token']
        self._api_client = APIClient(self._session, access_token)
        
        return self._token_data
    
    def download_performance_indicators(self, save_directory: str, 
                                      filename: str = "performance_indicators.xlsx",
                                      **params) -> str:
        """
        Faz download dos indicadores de performance
        
        Args:
            save_directory: Diretório para salvar o arquivo
            filename: Nome do arquivo
            **params: Parâmetros customizados para a API
            
        Returns:
            str: Caminho completo do arquivo salvo
        """
        if not self._api_client:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        
        # Garantir que o diretório existe
        ensure_directory(save_directory)
        
        # Obter endpoint e URL de download
        endpoint = self._api_client.get_performance_indicators(**params)
        download_url = endpoint.fetch_download_url()
        
        # Fazer download
        save_path = get_save_path(save_directory, filename)
        self._api_client.download_file(download_url, save_path)
        
        return save_path
    
    @property
    def is_authenticated(self) -> bool:
        """Verifica se o cliente está autenticado"""
        return self._api_client is not None
    
    @property
    def token_data(self) -> Dict[str, Any]:
        """Retorna os dados do token de acesso"""
        return self._token_data 