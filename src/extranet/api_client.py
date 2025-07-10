"""
Cliente API para Extranet - Modular e extensível
"""
import requests
from extranet.endpoints import PerformanceIndicatorsEndpoint, BaseEndpoint

class APIClient:
    """Cliente principal da API - Facilita o uso dos endpoints"""
    
    def __init__(self, session: requests.Session, access_token: str):
        self.session = session
        self.access_token = access_token
        self._endpoints = {}
    
    def get_endpoint(self, endpoint_class: type, **params) -> BaseEndpoint:
        """
        Obtém ou cria uma instância de endpoint
        
        Args:
            endpoint_class: Classe do endpoint
            **params: Parâmetros para o endpoint
            
        Returns:
            BaseEndpoint: Instância do endpoint
        """
        key = (endpoint_class, tuple(sorted(params.items())))
        
        if key not in self._endpoints:
            self._endpoints[key] = endpoint_class(self.session, self.access_token, **params)
        
        return self._endpoints[key]
    
    def download_file(self, url: str, save_path: str):
        """
        Faz download de um arquivo
        
        Args:
            url: URL do arquivo
            save_path: Caminho para salvar o arquivo
        """
        response = self.session.get(url)
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
    
    # Métodos de conveniência para endpoints específicos
    def get_performance_indicators(self, **params) -> PerformanceIndicatorsEndpoint:
        """Obtém endpoint de indicadores de performance"""
        return self.get_endpoint(PerformanceIndicatorsEndpoint, **params) 