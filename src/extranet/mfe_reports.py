"""
Gerenciador de relatórios de Portfolio MFE
"""
import time
import requests
from typing import Dict, Any, List, Optional
from pathlib import Path
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MFEReportManager:
    """
    Gerenciador para relatórios de Portfolio MFE

    Gerencia o fluxo completo: criação do relatório, verificação de status e download
    """

    def __init__(self, session: requests.Session, access_token: str):
        """
        Inicializa o gerenciador de relatórios MFE

        Args:
            session: Sessão HTTP autenticada
            access_token: Token JWT de acesso
            user: Objeto MFEUser com os dados do usuário
        """
        self.session = session
        self.access_token = access_token
        # URL base para o serviço MFE
        self.base_url = "https://order-table-service.prd.franqueado.grupoboticario.digital"

        # Headers padrão para todas as requisições
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9,pt;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://extranet.grupoboticario.com.br/',
            'Authorization': f'Bearer {access_token}',
            'X-Api-Key': 'bqj9BShlL63Z9xn2AqYTD76FOYp9Qoyw7nptaCeK',
            'Origin': 'https://extranet.grupoboticario.com.br',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'cross-site',
            'Priority': 'u=1, i',
            'Pragma': 'no-cache',
            'Cache-Control': 'no-cache'
        }

    def create_portfolio_export(self, business_unit: str, file_type: str = "csv", 
                               channel: str = "", cycle: str = "", page: int = 1, 
                               limit: int = 30, order: str = "cycleCode", 
                               sort: str = "ASC", search: str = "", 
                               hidden_columns: str = "") -> str:
        """
        Cria um novo relatório de portfolio MFE

        Args:
            business_unit: Unidade de negócio (ex: "BOT")
            file_type: Tipo do arquivo ("csv" ou "xlsx")
            channel: Canal (opcional)
            cycle: Ciclo (opcional)
            page: Página (padrão: 1)
            limit: Limite de registros (padrão: 30)
            order: Campo para ordenação (padrão: "cycleCode")
            sort: Direção da ordenação (padrão: "ASC")
            search: Termo de busca (opcional)
            hidden_columns: Colunas ocultas (opcional)

        Returns:
            str: ID da requisição criada

        Raises:
            Exception: Se a criação do relatório falhar
        """
        logger.info(f"Criando relatório de portfolio para business unit: {business_unit}")

        # Validação dos dados de entrada
        if not business_unit:
            raise Exception("Business unit não pode estar vazio")

        if file_type not in ["csv", "xlsx"]:
            raise Exception(f"Tipo de arquivo inválido: {file_type}. Use 'csv' ou 'xlsx'")

        # Construir parâmetros da query
        params = {
            'businessUnit': business_unit,
            'channel': channel,
            'cycle': cycle,
            'page': page,
            'limit': limit,
            'order': order,
            'sort': sort,
            'search': search,
            'hiddenColumns': hidden_columns,
            'extensionToExport': file_type
        }

        url = f"{self.base_url}/portfolio"

        # Log dos parâmetros para debug
        logger.debug(f"URL: {url}")
        logger.debug(f"Parâmetros: {params}")

        response = self.session.get(url, headers=self.headers, params=params)

        if response.status_code != 200:
            logger.error(f"Falha ao criar relatório de portfolio: {response.status_code} - {response.text}")
            raise Exception(f"Falha ao criar relatório de portfolio: {response.status_code}")

        data = response.json()
        logger.debug(f"Resposta completa: {data}")

        # Extrair ID da requisição
        request_id = data.get('data', {}).get('_id')
        if not request_id:
            raise Exception("ID não encontrado na resposta")

        logger.info(f"Relatório de portfolio criado com sucesso. ID: {request_id}")
        return request_id

    def get_exported_files(self) -> List[Dict[str, Any]]:
        """
        Obtém lista de todos os arquivos exportados

        Returns:
            List[Dict]: Lista de arquivos exportados com seus metadados

        Raises:
            Exception: Se a consulta falhar
        """
        logger.debug("Obtendo lista de arquivos exportados")

        url = f"{self.base_url}/getFilesExported"

        response = self.session.get(url, headers=self.headers)

        if response.status_code != 200:
            logger.error(f"Falha ao obter arquivos exportados: {response.status_code} - {response.text}")
            raise Exception(f"Falha ao obter arquivos exportados: {response.status_code}")

        data = response.json()
        logger.debug(f"Arquivos exportados encontrados: {len(data)}")

        return data

    def find_file_by_id(self, request_id: str) -> Optional[Dict[str, Any]]:
        """
        Encontra um arquivo específico pelo ID da requisição

        Args:
            request_id: ID da requisição do relatório

        Returns:
            Optional[Dict]: Dados do arquivo se encontrado, None caso contrário
        """
        logger.debug(f"Procurando arquivo com ID: {request_id}")

        files = self.get_exported_files()
        
        for file_data in files:
            if file_data.get('_id') == request_id:
                logger.info(f"Arquivo encontrado: {file_data.get('fileName')} - Status: {file_data.get('status')}")
                return file_data
        
        logger.warning(f"Arquivo com ID {request_id} não encontrado")
        return None

    def wait_for_export_completion(self, request_id: str, max_wait_time: int = 300, 
                                 check_interval: int = 10) -> Dict[str, Any]:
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
        time.sleep(2)  # Pequena pausa inicial
        start_time = time.time()

        while time.time() - start_time < max_wait_time:
            file_data = self.find_file_by_id(request_id)

            if not file_data:
                logger.warning(f"Relatório {request_id} não encontrado, aguardando...")
                time.sleep(check_interval)
                continue

            status = file_data.get('status')

            if status == 'completed':
                logger.info(f"Relatório {request_id} concluído com sucesso!")
                return file_data
            elif status == 'error':
                error_msg = file_data.get('message', 'Erro desconhecido')
                logger.error(f"Relatório {request_id} falhou: {error_msg}")
                raise Exception(f"Relatório falhou: {error_msg}")
            elif status == 'pending':
                logger.debug(f"Relatório {request_id} ainda em processamento...")
                time.sleep(check_interval)
            else:
                logger.warning(f"Status desconhecido para relatório {request_id}: {status}")
                time.sleep(check_interval)

        raise Exception(f"Tempo limite excedido aguardando relatório {request_id}")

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

    def generate_portfolio_report(self, business_unit: str, save_path: Path, 
                                file_type: str = "csv", **kwargs) -> Path:
        """
        Fluxo completo para gerar e baixar um relatório de portfolio MFE

        Args:
            business_unit: Unidade de negócio (ex: "BOT")
            save_path: Caminho onde salvar o arquivo
            file_type: Tipo do arquivo ("csv" ou "xlsx")
            **kwargs: Parâmetros adicionais para o relatório

        Returns:
            Path: Caminho do arquivo salvo

        Raises:
            Exception: Se qualquer etapa do processo falhar
        """
        logger.info(f"Iniciando geração de relatório de portfolio para business unit: {business_unit}")

        try:
            # 1. Criar o relatório
            request_id = self.create_portfolio_export(business_unit, file_type, **kwargs)

            # 2. Aguardar conclusão
            file_data = self.wait_for_export_completion(request_id)

            # 3. Obter URL de download
            file_url = file_data.get('downloadUrl')
            if not file_url:
                raise Exception("URL de download não encontrada")

            # 4. Fazer download
            file_path = self.download_report(file_url, save_path)

            logger.info(f"Relatório de portfolio gerado e baixado com sucesso: {file_path}")
            return file_path

        except Exception as e:
            logger.exception(f"Erro durante geração do relatório de portfolio: {e}")
            raise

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
        # Verifica se o relatório está pronto
        file_data = self.find_file_by_id(request_id)
        if not file_data:
            raise Exception(f"Relatório {request_id} não encontrado")

        if file_data.get('status') != 'completed':
            raise Exception(f"Relatório {request_id} não está pronto. Status: {file_data.get('status')}")

        # Obtém URL de download e faz o download
        file_url = file_data.get('downloadUrl')
        if not file_url:
            raise Exception("URL de download não encontrada")

        return self.download_report(file_url, save_path) 