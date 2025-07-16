"""
Configurações do sistema de autenticação e API
"""
from typing import Dict, Any

class ExtranetConfig:
    """Configurações centralizadas para o sistema Extranet"""
    # URLs base
    BASE_URL = "https://login.extranet.grupoboticario.com.br/1e6392bd-5377-48f0-9a8e-467f5b381b18"
    REDIRECT_URL = "https%3A%2F%2Fextranet.grupoboticario.com.br%2Fauth%2Fcallback"
    # Configurações OAuth2
    CLIENT_ID = "b3001e60-a8e0-4da8-82ba-c3a701405f08"
    RESOURCE_ID = "a6cd4fe6-3d71-455a-b99d-f458a07cc0d1"
    APIGEE = "B2C_1A_JIT_SIGNUPORSIGNIN_FEDCORP_APIGEE_PRD"
    # Headers padrão
    DEFAULT_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0',
    }

    @classmethod
    def get_auth_config(cls) -> Dict[str, Any]:
        """Retorna as configurações necessárias para o processo de autenticação"""
        return {
            "base_url": cls.BASE_URL,
            "client_id": cls.CLIENT_ID,
            "redirect_url": cls.REDIRECT_URL,
            "resource_id": cls.RESOURCE_ID,
            "apigee": cls.APIGEE,
            "headers": cls.DEFAULT_HEADERS
        }

    @classmethod
    def get_endpoint_config(cls) -> Dict[str, Any]:
        """Retorna as configurações necessárias para interação com a API"""
        return {
            "headers": cls.DEFAULT_HEADERS
        }
