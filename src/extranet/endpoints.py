"""
Exemplos de endpoints customizados para o sistema Extranet

Este arquivo demonstra como criar novos endpoints seguindo o padrão estabelecido.
"""

from typing import Dict, Any
from abc import ABC, abstractmethod
import requests
from extranet.config import ExtranetConfig

class BaseEndpoint(ABC):
    """Classe base para endpoints da API"""
    
    def __init__(self, session: requests.Session, access_token: str):
        self.session = session
        self.access_token = access_token
        self.config = ExtranetConfig.get_api_config()
    
    @abstractmethod
    def get_url(self) -> str:
        """Retorna a URL do endpoint"""
        pass
    
    def get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "X-Api-Key": self.config['api_key'],
        }
    
    def fetch_download_url(self) -> str:
        """Obtém URL de download dos indicadores"""
        response = self.make_request(params=self.params)
        return response.json()['data']
    
    def make_request(self, method: str = "GET", **kwargs) -> requests.Response:
        """Faz requisição para o endpoint"""
        url = self.get_url()
        headers = self.get_headers()
        
        response = self.session.request(
            method=method,
            url=url,
            headers=headers,
            **kwargs
        )
        
        if response.status_code != 200:
            raise Exception(f"Falha na requisição: {response.status_code}")
        
        return response


class PerformanceIndicatorsEndpoint(BaseEndpoint):
    """Endpoint para indicadores de performance"""
    
    def __init__(self, session: requests.Session, access_token: str, **params):
        super().__init__(session, access_token)
        self.params = {
            "aggregation": "pdv",
            "orderBy": "customerReferred",
            "order": "DESC",
            "numPage": "1",
            "numRows": "7",
            "years": "2025",
            "pillars": "Todos",
            "startCurrentDate": "2025-07-01",
            "endCurrentDate": "2025-07-07",
            "startPreviousDate": "2024-07-02",
            "endPreviousDate": "2024-07-07",
            "calendarType": "calendar",
            "previousPeriodCycleType": "retail-year",
            "previousPeriodCalendarType": "retail-year",
            "hour": "00:00+-+23:00",
            "separationType": "businessDays",
            "download": "true",
            **params
        }
    
    def get_url(self) -> str:
        return f"{self.config['base_url']}/performance-indicators"
