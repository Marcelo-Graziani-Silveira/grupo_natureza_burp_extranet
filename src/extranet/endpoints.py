"""
Exemplos de endpoints personalizados para o sistema Extranet

Este arquivo demonstra como criar novos endpoints seguindo o padrão estabelecido.
"""
from typing import Dict, Any, Optional, Callable
from extranet.config import ExtranetConfig
from utils.logger import setup_logger
logger = setup_logger(__name__)

class Endpoint:
    """Classe base para endpoints da API Extranet"""

    def __init__(self, label: str, route: str,
                 key: str, params: Dict[str, Any],
                 filename: Optional[str] = None,
                 json_get_method: Callable = lambda json_obj: json_obj['data'],
                 custom_headers: Optional[Dict[str, str]] = None,
                 method: str = 'GET',
                 json_body: Optional[Dict[str, Any]] = None):
        self.label = label
        self.route = route
        self.key = key
        self.params = params
        self.filename = filename
        self.config = ExtranetConfig.get_endpoint_config()
        self.json_get_method = json_get_method
        self.custom_headers = custom_headers or {}
        self.method = method.upper()
        self.json_body = json_body
        logger.debug("Inicializando endpoint %s...", self.label)

    def get_url(self) -> str:
        """Constrói e retorna a URL completa do endpoint"""
        return f"{self.route}"

    def get_headers(self, access_token: str) -> Dict[str, str]:
        """
        Gera os headers HTTP necessários para requisições na API

        Args:
            access_token: Token de acesso JWT para autenticação

        Returns:
            Dicionário contendo todos os headers necessários
        """
        headers = self.config['headers'].copy()
        headers["Authorization"] = f"Bearer {access_token}"
        headers["X-Api-Key"] = self.key
        # Adiciona headers customizados se fornecidos
        headers.update(self.custom_headers)
        return headers
