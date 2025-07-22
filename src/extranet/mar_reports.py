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
        self.correlation_id = "4be393c9-5639-4869-8c0c-19b16ce976d5"
        
        # URLs base para diferentes tipos de relatórios
        self.base_urls = {
            "SEM": "https://mar-orders-bff-api.demanda-abastecimento.grupoboticario.digital",
            "STOCK": "https://mar-api-gateway-front.demanda-abastecimento.grupoboticario.digital/orders-bff"
        }
        
        # Headers padrão para todas as requisições
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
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
            'Priority': 'u=1, i',
            'Pragma': 'no-cache',
            'Cache-Control': 'no-cache',
            'Te': 'trailers'
        }
        
        # Headers específicos para STOCK (baseado no curl fornecido)
        self.stock_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://extranet.grupoboticario.com.br/',
            'Authorization': f'Bearer {access_token}',  # Apenas Bearer, sem Basic
            'X-Authorization': f'Bearer {access_token}',
            'X-Correlation-Id': '6334a290-b320-4347-89f2-9a0a1bf1dc7b',  # Correlation ID específico do STOCK
            'X-User-Id': self.user_id,
            'X-Username': 'lucas.neris',
            'Origin': 'https://extranet.grupoboticario.com.br',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'cross-site',
            'Priority': 'u=1, i',
            'Pragma': 'no-cache',
            'Cache-Control': 'no-cache',
            'Te': 'trailers'
        }

    def create_report(self, store_codes: List[int], report_type: str = "SEM", cp_id: str = "10145", 
                     file_type: str = "XLSX", user_name: str = "LUCAS GABRIEL DA SILVA NERIS") -> str:
        """
        Cria um novo relatório MAR
        
        Args:
            store_codes: Lista de códigos das lojas
            report_type: Tipo do relatório ("SEM" ou "STOCK")
            cp_id: ID do CP (padrão: 10145)
            file_type: Tipo do arquivo ("XLSX" ou "CSV")
            user_name: Nome do usuário para metadados
            
        Returns:
            str: ID da requisição criada
            
        Raises:
            Exception: Se a criação do relatório falhar
        """
        logger.info(f"Criando relatório {report_type} para {len(store_codes)} lojas")
        
        # Validação dos dados de entrada
        if not store_codes:
            raise Exception("Lista de códigos de lojas não pode estar vazia")
        
        if not cp_id:
            raise Exception("CP ID não pode estar vazio")
        
        if report_type not in self.base_urls:
            raise Exception(f"Tipo de relatório inválido: {report_type}. Use 'SEM' ou 'STOCK'")
        
        base_url = self.base_urls[report_type]
        
        # Construir payload e headers baseado no tipo de relatório
        if report_type == "SEM":
            payload = self._build_sem_payload(store_codes, cp_id, file_type)
            url = f"{base_url}/api/orderdraft/export/SEM"
            headers = self.headers.copy()
        elif report_type == "STOCK":
            payload = self._build_stock_payload(store_codes, cp_id, file_type, user_name)
            url = f"{base_url}/api/export/STOCK"
            headers = self.stock_headers.copy()
        
        headers['Content-Type'] = 'application/json'
        
        # Log do payload e headers para debug
        logger.debug(f"URL para {report_type}: {url}")
        logger.debug(f"Headers para {report_type}: {headers}")
        logger.debug(f"Payload sendo enviado para {report_type}: {payload}")
        
        response = self.session.post(url, headers=headers, json=payload)
        
        if response.status_code != 201:
            logger.error(f"Falha ao criar relatório {report_type}: {response.status_code} - {response.text}")
            raise Exception(f"Falha ao criar relatório {report_type}: {response.status_code}")
        
        data = response.json()
        logger.debug(f"Resposta completa para {report_type}: {data}")
        
        # STOCK retorna "id", SEM retorna "requestId"
        if report_type == "STOCK":
            request_id = data.get('id')
        else:
            request_id = data.get('requestId')
        
        if not request_id:
            raise Exception(f"ID não encontrado na resposta para {report_type}")
        
        logger.info(f"Relatório {report_type} criado com sucesso. ID: {request_id}")
        return request_id

    def _build_sem_payload(self, store_codes: List[int], cp_id: str, file_type: str) -> Dict[str, Any]:
        """Constrói payload para relatório SEM"""
        return {
            "storeCodes": store_codes,
            "cpId": int(cp_id),
            "fileType": file_type,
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

    def _build_stock_payload(self, store_codes: List[int], cp_id: str, file_type: str, user_name: str) -> Dict[str, Any]:
        """Constrói payload para relatório STOCK"""
        from datetime import datetime
        
        current_time = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        file_name = f"Consulta de estoque {datetime.now().strftime('%d-%m-%Y')} {store_codes[0]}.{file_type}"
        
        return {
            "storeCodes": [str(code) for code in store_codes],
            "cpId": int(cp_id),
            "fileType": file_type,
            "userId": self.user_id,
            "metadata": {
                "storeCodes": [str(code) for code in store_codes],
                "userName": user_name,
                "fileFormattedName": file_name,
                "create_at": current_time,
                "exportType": "STOCK"
            },
            "validateOnRequest": True
        }

    def check_report_status(self, request_id: str, report_type: str = "SEM") -> Dict[str, Any]:
        """
        Verifica o status de um relatório específico
        
        Args:
            request_id: ID da requisição do relatório
            report_type: Tipo do relatório ("SEM" ou "STOCK")
            
        Returns:
            Dict: Dados do relatório incluindo status e informações de download
            
        Raises:
            Exception: Se a verificação falhar
        """
        logger.debug(f"Verificando status do relatório {report_type}: {request_id}")
        
        if report_type not in self.base_urls:
            raise Exception(f"Tipo de relatório inválido: {report_type}")
        
        base_url = self.base_urls[report_type]
        
        if report_type == "SEM":
            url = f"{base_url}/api/orderdraft/export/SEM/sidebar"
            params = {
                'userId': self.user_id,
                'viewed': 'true'
            }
            headers = self.headers
        elif report_type == "STOCK":
            url = f"{base_url}/api/export/STOCK/sidebar"
            params = {
                'userId': self.user_id,
                'viewed': 'true'
            }
            headers = self.stock_headers
        
        response = self.session.get(url, headers=headers, params=params)
        
        if response.status_code != 200:
            logger.error(f"Falha ao verificar status {report_type}: {response.status_code} - {response.text}")
            raise Exception(f"Falha ao verificar status {report_type}: {response.status_code}")
        
        data = response.json()
        items = data.get('items', [])
        
        # Procura pelo relatório específico
        for item in items:
            if item.get('requestId') == request_id:
                logger.info(f"Status do relatório {report_type} {request_id}: {item.get('status')}")
                return item
        
        logger.warning(f"Relatório {report_type} {request_id} não encontrado na lista")
        return {}

    def wait_for_report_completion(self, request_id: str, report_type: str = "SEM", 
                                 max_wait_time: int = 2700, check_interval: int = 30) -> Dict[str, Any]:
        """
        Aguarda até que o relatório esteja pronto para download
        
        Args:
            request_id: ID da requisição do relatório
            report_type: Tipo do relatório ("SEM" ou "STOCK")
            max_wait_time: Tempo máximo de espera em segundos (padrão: 5 minutos)
            check_interval: Intervalo entre verificações em segundos (padrão: 10s)
            
        Returns:
            Dict: Dados do relatório quando estiver pronto
            
        Raises:
            Exception: Se o tempo limite for excedido ou ocorrer erro
        """
        logger.info(f"Aguardando conclusão do relatório {report_type} {request_id}")
        
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            report_data = self.check_report_status(request_id, report_type)
            
            if not report_data:
                logger.warning(f"Relatório {report_type} {request_id} não encontrado, aguardando...")
                time.sleep(check_interval)
                continue
            
            status = report_data.get('status')
            
            if status == 'SUCCESS':
                logger.info(f"Relatório {report_type} {request_id} concluído com sucesso!")
                return report_data
            elif status == 'ERROR':
                error_msg = report_data.get('message', 'Erro desconhecido')
                logger.error(f"Relatório {report_type} {request_id} falhou: {error_msg}")
                raise Exception(f"Relatório {report_type} falhou: {error_msg}")
            elif status in ['CREATED', 'PROCESSING']:
                logger.debug(f"Relatório {report_type} {request_id} ainda em processamento...")
                time.sleep(check_interval)
            else:
                logger.warning(f"Status desconhecido para relatório {report_type} {request_id}: {status}")
                time.sleep(check_interval)
        
        raise Exception(f"Tempo limite excedido aguardando relatório {report_type} {request_id}")

    def get_download_url(self, request_id: str, report_type: str = "SEM") -> str:
        """
        Obtém a URL de download para um relatório concluído
        
        Args:
            request_id: ID da requisição do relatório
            report_type: Tipo do relatório ("SEM" ou "STOCK")
            
        Returns:
            str: URL de download do arquivo
            
        Raises:
            Exception: Se não conseguir obter a URL de download
        """
        logger.info(f"Obtendo URL de download para relatório {report_type} {request_id}")
        
        if report_type not in self.base_urls:
            raise Exception(f"Tipo de relatório inválido: {report_type}")
        
        base_url = self.base_urls[report_type]
        
        if report_type == "SEM":
            url = f"{base_url}/api/orderdraft/export/{request_id}/download"
            headers = self.headers
        elif report_type == "STOCK":
            url = f"{base_url}/api/export/{request_id}/download"
            headers = self.stock_headers
        
        params = {'redirect': 'false'}
        
        response = self.session.get(url, headers=headers, params=params)
        
        if response.status_code != 200:
            logger.error(f"Falha ao obter URL de download {report_type}: {response.status_code} - {response.text}")
            raise Exception(f"Falha ao obter URL de download {report_type}: {response.status_code}")
        
        data = response.json()
        file_url = data.get('fileUrl')
        
        if not file_url:
            raise Exception("URL de download não encontrada na resposta")
        
        logger.info(f"URL de download obtida para {report_type}: {file_url[:50]}...")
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

    def generate_report(self, store_codes: List[int], save_path: Path, report_type: str = "SEM", 
                       cp_id: str = "10145", file_type: str = "XLSX", 
                       user_name: str = "LUCAS GABRIEL DA SILVA NERIS") -> Path:
        """
        Fluxo completo para gerar e baixar um relatório MAR
        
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
            Exception: Se qualquer etapa do processo falhar
        """
        logger.info(f"Iniciando geração de relatório {report_type} para {len(store_codes)} lojas")
        
        try:
            # 1. Criar o relatório
            request_id = self.create_report(store_codes, report_type, cp_id, file_type, user_name)
            
            # 2. Aguardar conclusão
            report_data = self.wait_for_report_completion(request_id, report_type)
            
            # 3. Obter URL de download
            file_url = self.get_download_url(request_id, report_type)
            
            # 4. Fazer download
            file_path = self.download_report(file_url, save_path)
            
            logger.info(f"Relatório {report_type} gerado e baixado com sucesso: {file_path}")
            return file_path
            
        except Exception as e:
            logger.exception(f"Erro durante geração do relatório {report_type}: {e}")
            raise 
