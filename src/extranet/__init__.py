"""
Sistema Extranet - Cliente de autenticação e API modular

Exemplo de uso:
    from extranet import ExtranetClient
    
    client = ExtranetClient()
    client.authenticate("usuario", "senha")
    client.download_performance_indicators("./downloads/")
"""

from .client import ExtranetClient
from .authenticator import Authenticator
from .api_client import APIClient
from .endpoints import BaseEndpoint, PerformanceIndicatorsEndpoint
from .config import ExtranetConfig

__all__ = [
    'ExtranetClient',
    'Authenticator', 
    'APIClient',
    'BaseEndpoint',
    'PerformanceIndicatorsEndpoint',
    'ExtranetConfig'
]
