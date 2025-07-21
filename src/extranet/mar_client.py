"""
Cliente específico para relatórios de Reposição MAR
"""
from pathlib import Path
from typing import List
from .authenticator import Authenticator
from .mar_reports import MARReportManager
from utils.logger import setup_logger
from utils.path import get_login_from_json

logger = setup_logger(__name__)

creds = get_login_from_json(credfile='login_extranet.json')

class MARClient:
    """
    Cliente específico para relatórios de Reposição MAR
    
    Integra com o sistema de autenticação existente e fornece interface simples
    para geração e download de relatórios
    """
    
    def __init__(self):
        self._authenticator = None
        self._session = None
        self._token_data = None
        self._mar_manager = None
        logger.debug("MARClient inicializado")
    
    def authenticate(self, username: str = creds['user'], password: str = creds['password']) -> dict:
        """
        Realiza a autenticação no sistema Extranet
        
        Args:
            username: Nome de usuário para login
            password: Senha do usuário
            
        Returns:
            dict: Dados do token de acesso
            
        Raises:
            Exception: Se a autenticação falhar
        """
        logger.info("Iniciando autenticação para relatórios MAR")
        
        try:
            self._authenticator = Authenticator()
            self._token_data, self._session = self._authenticator.authenticate(username, password)
            
            # Inicializa o gerenciador de relatórios MAR
            access_token = self._token_data.get('access_token')
            self._mar_manager = MARReportManager(self._session, access_token)
            
            logger.info("Autenticação concluída com sucesso")
            return self._token_data
            
        except Exception as e:
            logger.exception(f"Falha na autenticação: {e}")
            raise
    
    def generate_report(self, store_codes: List[int], save_path: Path, report_type: str = "SEM", 
                       cp_id: str = "10145", file_type: str = "XLSX", 
                       user_name: str = "LUCAS GABRIEL DA SILVA NERIS") -> Path:
        """
        Gera e baixa um relatório MAR
        
        Args:
            store_codes: Lista de códigos das lojas
            save_path: Caminho onde salvar o arquivo
            report_type: Tipo do relatório ("SEM" ou "STOCK")
            cp_id: ID do CP (padrão: 10145)
            file_type: Tipo do arquivo ("XLSX" ou "CSV")
            user_name: Nome do usuário para metadados
            
        Returns:
            Path: Caminho do arquivo salvo
            
        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mar_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        
        return self._mar_manager.generate_report(store_codes, save_path, report_type, cp_id, file_type, user_name)
    
    def create_report_only(self, store_codes: List[int], report_type: str = "SEM", 
                          cp_id: str = "10145", file_type: str = "XLSX", 
                          user_name: str = "LUCAS GABRIEL DA SILVA NERIS") -> str:
        """
        Apenas cria um relatório sem aguardar conclusão
        
        Args:
            store_codes: Lista de códigos das lojas
            report_type: Tipo do relatório ("SEM" ou "STOCK")
            cp_id: ID do CP (padrão: 10145)
            file_type: Tipo do arquivo ("XLSX" ou "CSV")
            user_name: Nome do usuário para metadados
            
        Returns:
            str: ID da requisição criada
            
        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mar_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        
        return self._mar_manager.create_report(store_codes, report_type, cp_id, file_type, user_name)
    
    def check_report_status(self, request_id: str, report_type: str = "SEM") -> dict:
        """
        Verifica o status de um relatório específico
        
        Args:
            request_id: ID da requisição do relatório
            report_type: Tipo do relatório ("SEM" ou "STOCK")
            
        Returns:
            dict: Dados do relatório
            
        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mar_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        
        return self._mar_manager.check_report_status(request_id, report_type)
    
    def download_existing_report(self, request_id: str, save_path: Path, report_type: str = "SEM") -> Path:
        """
        Baixa um relatório já existente pelo request_id
        
        Args:
            request_id: ID da requisição do relatório
            save_path: Caminho onde salvar o arquivo
            report_type: Tipo do relatório ("SEM" ou "STOCK")
            
        Returns:
            Path: Caminho do arquivo salvo
            
        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mar_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        
        # Verifica se o relatório está pronto
        report_data = self._mar_manager.check_report_status(request_id, report_type)
        if report_data.get('status') != 'SUCCESS':
            raise Exception(f"Relatório {request_id} não está pronto. Status: {report_data.get('status')}")
        
        # Obtém URL de download e faz o download
        file_url = self._mar_manager.get_download_url(request_id, report_type)
        return self._mar_manager.download_report(file_url, save_path) 