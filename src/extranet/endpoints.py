"""
Exemplos de endpoints personalizados para o sistema Extranet

Este arquivo demonstra como criar novos endpoints seguindo o padrão estabelecido.
"""
from typing import Dict
from extranet.config import ExtranetConfig
from utils.logger import setup_logger
logger = setup_logger(__name__)

class Endpoint:
    """Classe base para endpoints da API Extranet"""

    def __init__(self, label: str, route: str, params: Dict[str, str]):
        self.label = label
        self.route = route
        self.params = params
        self.config = ExtranetConfig.get_api_config()
        logger.debug("Inicializando endpoint %s...", self.label)

    def get_url(self) -> str:
        """Constrói e retorna a URL completa do endpoint"""
        return f"{self.config['api_base_url']}/{self.route}"

    def get_headers(self, access_token: str) -> Dict[str, str]:
        """
        Gera os headers HTTP necessários para requisições na API

        Args:
            access_token: Token de acesso JWT para autenticação

        Returns:
            Dicionário contendo todos os headers necessários
        """
        headers = self.config['headers']
        headers["Authorization"] = f"Bearer {access_token}"
        headers["X-Api-Key"] = self.config['api_key']
        return headers
