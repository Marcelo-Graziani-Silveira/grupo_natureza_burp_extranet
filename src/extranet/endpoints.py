"""
Exemplos de endpoints customizados para o sistema Extranet

Este arquivo demonstra como criar novos endpoints seguindo o padrão estabelecido.
"""
from typing import Dict
from extranet.config import ExtranetConfig
from utils.logger import setup_logger
logger = setup_logger(__name__)

class Endpoint:
    """Classe base para endpoints da API"""

    def __init__(self, label: str, route: str, params: Dict[str, str]):
        self.label = label
        self.route = route
        self.params = params
        self.config = ExtranetConfig.get_api_config()
        logger.debug("Inicializando endpoint %s...", self.label)

    def get_url(self) -> str:
        """Retorna a URL do endpoint"""
        return f"{self.config['api_base_url']}/{self.route}"

    def get_headers(self, access_token: str) -> Dict[str, str]:
        headers = self.config['headers']
        headers["Authorization"] = f"Bearer {access_token}"
        headers["X-Api-Key"] = self.config['api_key']
        return headers
