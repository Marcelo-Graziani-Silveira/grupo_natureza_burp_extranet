"""
Configurações do sistema de autenticação e API
"""
from typing import Dict, Any

class ExtranetConfig:
    """Configurações centralizadas para o sistema Extranet"""
    
    # URLs base
    BASE_URL = "https://login.extranet.grupoboticario.com.br"
    API_BASE_URL = "https://gi-lojadigital.prd.franqueado.grupoboticario.digital"
    
    # Configurações OAuth2
    CLIENT_ID = "your_client_id_here"  # Substitua pelo ID real
    REDIRECT_URL = "https://login.extranet.grupoboticario.com.br"
    RESOURCE_ID = "your_resource_id_here"  # Substitua pelo ID real
    APIGEE = "B2C_1A_JIT_SIGNUPORSIGNIN_FEDCORP_APIGEE_PRD"
    
    # API Keys
    API_KEY = "sAO3i5LOxf8qQ4BfPcmf6COSTGSnUIR1k8dpskQ7"
    
    # Headers padrão
    DEFAULT_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    @classmethod
    def get_auth_config(cls) -> Dict[str, Any]:
        """Retorna configurações para autenticação"""
        return {
            "base_url": cls.BASE_URL,
            "client_id": cls.CLIENT_ID,
            "redirect_url": cls.REDIRECT_URL,
            "resource_id": cls.RESOURCE_ID,
            "apigee": cls.APIGEE,
            "headers": cls.DEFAULT_HEADERS
        }
    
    @classmethod
    def get_api_config(cls) -> Dict[str, Any]:
        """Retorna configurações para API"""
        return {
            "base_url": cls.API_BASE_URL,
            "api_key": cls.API_KEY,
            "headers": cls.DEFAULT_HEADERS
        } 