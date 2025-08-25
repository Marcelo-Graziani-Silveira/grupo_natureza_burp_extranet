"""
Cliente específico para relatórios de Portfolio MFE
"""
from pathlib import Path
from typing import List, Dict, Any
from extranet.authenticator import Authenticator
from extranet.mfe_reports import MFEReportManager
from utils.logger import setup_logger
from utils.path import get_creds_from_json

logger = setup_logger(__name__)

creds = get_creds_from_json(credfile='login_extranet.json')

class MFEClient:
    """
    Cliente específico para relatórios de Portfolio MFE

    Integra com o sistema de autenticação existente e fornece interface simples
    para geração e download de relatórios
    """

    def __init__(self):
        self._authenticator = None
        self._session = None
        self._token_data = None
        self._mfe_manager = None
        logger.debug("MFEClient inicializado")

    def authenticate(self, username: str, password: str) -> dict:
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
        logger.info("Iniciando autenticação para relatórios MFE")

        try:
            self._authenticator = Authenticator()
            self._token_data, self._session = self._authenticator.authenticate(username, password)

            # Inicializa o gerenciador de relatórios MFE
            access_token = self._token_data.get('access_token') or ""
            self._mfe_manager = MFEReportManager(self._session, access_token)

            logger.info("Autenticação concluída com sucesso")
            return self._token_data

        except Exception as e:
            logger.exception(f"Falha na autenticação: {e}")
            raise

    def generate_portfolio_report(self, business_unit: str, save_path: Path, 
                                file_type: str = "csv", **kwargs) -> Path:
        """
        Gera e baixa um relatório de portfolio MFE

        Args:
            business_unit: Unidade de negócio (ex: "BOT")
            save_path: Caminho onde salvar o arquivo
            file_type: Tipo do arquivo ("csv" ou "xlsx")
            **kwargs: Parâmetros adicionais para o relatório

        Returns:
            Path: Caminho do arquivo salvo

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mfe_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        return self._mfe_manager.generate_portfolio_report(business_unit, save_path, file_type, **kwargs)

    def create_portfolio_export_only(self, business_unit: str, file_type: str = "csv", 
                                   **kwargs) -> str:
        """
        Apenas cria um relatório de portfolio sem aguardar conclusão

        Args:
            business_unit: Unidade de negócio (ex: "BOT")
            file_type: Tipo do arquivo ("csv" ou "xlsx")
            **kwargs: Parâmetros adicionais para o relatório

        Returns:
            str: ID da requisição criada

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mfe_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        return self._mfe_manager.create_portfolio_export(business_unit, file_type, **kwargs)

    def check_export_status(self, request_id: str) -> Dict[str, Any]:
        """
        Verifica o status de um relatório específico

        Args:
            request_id: ID da requisição do relatório

        Returns:
            dict: Dados do relatório

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mfe_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        return self._mfe_manager.find_file_by_id(request_id) or {}

    def get_all_exported_files(self) -> List[Dict[str, Any]]:
        """
        Obtém lista de todos os arquivos exportados

        Returns:
            List[Dict]: Lista de arquivos exportados

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mfe_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        return self._mfe_manager.get_exported_files()

    def wait_for_export_completion(self, request_id: str, max_wait_time: int = 300, 
                                 check_interval: int = 10) -> Dict[str, Any]:
        """
        Aguarda até que o relatório esteja pronto para download

        Args:
            request_id: ID da requisição do relatório
            max_wait_time: Tempo máximo de espera em segundos (padrão: 5 minutos)
            check_interval: Intervalo entre verificações em segundos (padrão: 10s)

        Returns:
            dict: Dados do relatório quando estiver pronto

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mfe_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        return self._mfe_manager.wait_for_export_completion(request_id, max_wait_time, check_interval)

    def download_existing_report(self, request_id: str, save_path: Path) -> Path:
        """
        Baixa um relatório já existente pelo request_id

        Args:
            request_id: ID da requisição do relatório
            save_path: Caminho onde salvar o arquivo

        Returns:
            Path: Caminho do arquivo salvo

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro
        """
        if not self._mfe_manager:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        return self._mfe_manager.download_existing_report(request_id, save_path) 
