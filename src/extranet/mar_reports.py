"""
Gerenciador de relatórios de Reposição MAR
"""
import time
import requests
from typing import Dict, Any, List, Optional
from pathlib import Path
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MARReportManager:
    """
    Gerenciador para relatórios de Reposição MAR
    
    Gerencia o fluxo completo: criação do relatório, verificação de status e download
    """
    
    def __init__(self, session: requests.Session, access_token: str, user_id: str = "192746"):
        """
        Inicializa o gerenciador de relatórios MAR
        
        Args:
            session: Sessão HTTP autenticada
            access_token: Token JWT de acesso
            user_id: ID do usuário (padrão: 192746 para lucas.neris)
        """
        self.session = session
        self.access_token = access_token
        self.user_id = user_id
        self.base_url = "https://mar-orders-bff-api.demanda-abastecimento.grupoboticario.digital"
        self.correlation_id = "4be393c9-5639-4869-8c0c-19b16ce976d5"
        
        # Headers padrão para todas as requisições
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; rv:140.0) Gecko/20100101 Firefox/140.0',
            'Accept': '*/*',
            'Accept-Language': 'en-US',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://extranet.grupoboticario.com.br/',
            'Authorization': 'Basic b2NVc2VySW50ZXJuYWw6Nk5RV0BOU2M1anpEUy1oeg==',
            'X-Authorization': f'Bearer {access_token}',
            'X-Correlation-Id': self.correlation_id,
            'X-User-Id': self.user_id,
            'X-Username': 'lucas.neris',
            'Origin': 'https://extranet.grupoboticario.com.br',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'cross-site',
            'Pragma': 'no-cache',
            'Cache-Control': 'no-cache'
        }

    def create_report(self, store_codes: List[int], cp_id: str = "10145") -> str:
        """
        Cria um novo relatório de reposição MAR
        
        Args:
            store_codes: Lista de códigos das lojas
            cp_id: ID do CP (padrão: 10145)
            
        Returns:
            str: ID da requisição criada
            
        Raises:
            Exception: Se a criação do relatório falhar
        """
        logger.info(f"Criando relatório para {len(store_codes)} lojas")
        
        url = f"{self.base_url}/api/orderdraft/export/SEM"
        
        payload = {
            "storeCodes": store_codes,
            "cpId": cp_id,
            "fileType": "XLSX",
            "userId": self.user_id,
            "metadata": {
                "storeCodes": [str(code) for code in store_codes]
            },
            "filterHistoricPeriod": "12 Meses",
            "itemFiltersExport": {
                "analyzed": None,
                "brandGroupCode": None,
                "isCritical": None,
                "itemStatus": None,
                "promotion": None,
                "purchaseSuggestion": None,
                "salesCurve": None,
                "subCategoryCode": None,
                "codeProductLine": None
            }
        }
        
        headers = self.headers.copy()
        headers['Content-Type'] = 'application/json'
        
        response = self.session.post(url, headers=headers, json=payload)
        
        if response.status_code != 201:
            logger.error(f"Falha ao criar relatório: {response.status_code} - {response.text}")
            raise Exception(f"Falha ao criar relatório: {response.status_code}")
        
        data = response.json()
        request_id = data.get('requestId')
        
        if not request_id:
            raise Exception("RequestId não encontrado na resposta")
        
        logger.info(f"Relatório criado com sucesso. RequestId: {request_id}")
        return request_id

    def check_report_status(self, request_id: str) -> Dict[str, Any]:
        """
        Verifica o status de um relatório específico
        
        Args:
            request_id: ID da requisição do relatório
            
        Returns:
            Dict: Dados do relatório incluindo status e informações de download
            
        Raises:
            Exception: Se a verificação falhar
        """
        logger.debug(f"Verificando status do relatório: {request_id}")
        
        url = f"{self.base_url}/api/orderdraft/export/SEM/sidebar"
        params = {
            'userId': self.user_id,
            'viewed': 'true'
        }
        
        response = self.session.get(url, headers=self.headers, params=params)
        
        if response.status_code != 200:
            logger.error(f"Falha ao verificar status: {response.status_code} - {response.text}")
            raise Exception(f"Falha ao verificar status: {response.status_code}")
        
        data = response.json()
        items = data.get('items', [])
        
        # Procura pelo relatório específico
        for item in items:
            if item.get('requestId') == request_id:
                logger.info(f"Status do relatório {request_id}: {item.get('status')}")
                return item
        
        logger.warning(f"Relatório {request_id} não encontrado na lista")
        return {}

    def wait_for_report_completion(self, request_id: str, max_wait_time: int = 300, check_interval: int = 10) -> Dict[str, Any]:
        """
        Aguarda até que o relatório esteja pronto para download
        
        Args:
            request_id: ID da requisição do relatório
            max_wait_time: Tempo máximo de espera em segundos (padrão: 5 minutos)
            check_interval: Intervalo entre verificações em segundos (padrão: 10s)
            
        Returns:
            Dict: Dados do relatório quando estiver pronto
            
        Raises:
            Exception: Se o tempo limite for excedido ou ocorrer erro
        """
        logger.info(f"Aguardando conclusão do relatório {request_id}")
        
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            report_data = self.check_report_status(request_id)
            
            if not report_data:
                logger.warning(f"Relatório {request_id} não encontrado, aguardando...")
                time.sleep(check_interval)
                continue
            
            status = report_data.get('status')
            
            if status == 'SUCCESS':
                logger.info(f"Relatório {request_id} concluído com sucesso!")
                return report_data
            elif status == 'ERROR':
                error_msg = report_data.get('message', 'Erro desconhecido')
                logger.error(f"Relatório {request_id} falhou: {error_msg}")
                raise Exception(f"Relatório falhou: {error_msg}")
            elif status in ['CREATED', 'PROCESSING']:
                logger.debug(f"Relatório {request_id} ainda em processamento...")
                time.sleep(check_interval)
            else:
                logger.warning(f"Status desconhecido para relatório {request_id}: {status}")
                time.sleep(check_interval)
        
        raise Exception(f"Tempo limite excedido aguardando relatório {request_id}")

    def get_download_url(self, request_id: str) -> str:
        """
        Obtém a URL de download para um relatório concluído
        
        Args:
            request_id: ID da requisição do relatório
            
        Returns:
            str: URL de download do arquivo
            
        Raises:
            Exception: Se não conseguir obter a URL de download
        """
        logger.info(f"Obtendo URL de download para relatório {request_id}")
        
        url = f"{self.base_url}/api/orderdraft/export/{request_id}/download"
        params = {'redirect': 'false'}
        
        response = self.session.get(url, headers=self.headers, params=params)
        
        if response.status_code != 200:
            logger.error(f"Falha ao obter URL de download: {response.status_code} - {response.text}")
            raise Exception(f"Falha ao obter URL de download: {response.status_code}")
        
        data = response.json()
        file_url = data.get('fileUrl')
        
        if not file_url:
            raise Exception("URL de download não encontrada na resposta")
        
        logger.info(f"URL de download obtida: {file_url[:50]}...")
        return file_url

    def download_report(self, file_url: str, save_path: Path) -> Path:
        """
        Faz o download do arquivo do relatório
        
        Args:
            file_url: URL de download do arquivo
            save_path: Caminho onde salvar o arquivo
            
        Returns:
            Path: Caminho do arquivo salvo
            
        Raises:
            Exception: Se o download falhar
        """
        logger.info(f"Fazendo download do arquivo para: {save_path}")
        
        # Garante que o diretório existe
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        response = self.session.get(file_url, stream=True)
        
        if response.status_code != 200:
            logger.error(f"Falha no download: {response.status_code}")
            raise Exception(f"Falha no download: {response.status_code}")
        
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        file_size = save_path.stat().st_size
        logger.info(f"Download concluído: {file_size} bytes - {save_path}")
        
        return save_path

    def generate_report(self, store_codes: List[int], save_path: Path, cp_id: str = "10145") -> Path:
        """
        Fluxo completo para gerar e baixar um relatório de reposição MAR
        
        Args:
            store_codes: Lista de códigos das lojas
            save_path: Caminho onde salvar o arquivo
            cp_id: ID do CP (padrão: 10145)
            
        Returns:
            Path: Caminho do arquivo salvo
            
        Raises:
            Exception: Se qualquer etapa do processo falhar
        """
        logger.info(f"Iniciando geração de relatório para {len(store_codes)} lojas")
        
        try:
            # 1. Criar o relatório
            request_id = self.create_report(store_codes, cp_id)
            
            # 2. Aguardar conclusão
            report_data = self.wait_for_report_completion(request_id)
            
            # 3. Obter URL de download
            file_url = self.get_download_url(request_id)
            
            # 4. Fazer download
            file_path = self.download_report(file_url, save_path)
            
            logger.info(f"Relatório gerado e baixado com sucesso: {file_path}")
            return file_path
            
        except Exception as e:
            logger.exception(f"Erro durante geração do relatório: {e}")
            raise 