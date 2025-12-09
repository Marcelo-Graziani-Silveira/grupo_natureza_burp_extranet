"""
Cliente principal do Extranet - Interface simples e unificada
"""
import os
import time
from pathlib import Path
from typing import Dict, Any
from requests.exceptions import RequestException, HTTPError
from extranet.authenticator import Authenticator
from extranet.endpoints import Endpoint
from utils.path import generate_unique_filename

from utils.logger import setup_logger
logger = setup_logger(__name__)


class ExtranetClient:
    """
    Cliente unificado para integração com o sistema Extranet

    Combina funcionalidades de autenticação e acesso à API em uma interface simplificada
    """

    def __init__(self):
        self._authenticator = None
        self._session = None
        self._token_data = None
        logger.debug("ExtranetClient inicializado")

    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        """
        Realiza a autenticação no sistema Extranet

        Args:
            username: Nome de usuário para login
            password: Senha do usuário

        Returns:
            Dict: Dicionário contendo os dados do token de acesso (access_token, refresh_token, etc)

        Raises:
            Exception: Caso a autenticação falhe
        """
        logger.info("Iniciando processo de autenticação")
        self._authenticator = Authenticator()

        try:
            self._token_data, self._session = self._authenticator.authenticate(username, password)
            logger.info(
                "Autenticação bem-sucedida! Token expira em: %ss", 
                self._token_data.get('expires_in', 'N/A')
            )
            return self._token_data
        except Exception as e:
            logger.exception("Falha na autenticação: %s", e)
            raise

    def fetch_download_url(self, endpoint: Endpoint) -> str:
        """
        Obtém a URL para download dos dados de um endpoint específico

        Args:
            endpoint: Objeto Endpoint configurado para o recurso desejado

        Returns:
            str: URL para download dos dados

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro na requisição
        """
        logger.debug("Obtendo URL de download para endpoint: %s", endpoint.label)
        if not self._session or not self._token_data:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        access_token = str(self._token_data.get('access_token'))

        url = endpoint.get_url()
        headers = endpoint.get_headers(access_token)

        # Log dos parâmetros enviados para debug
        logger.info("=== DETALHES DA REQUISIÇÃO ===")
        logger.info("Método HTTP: %s", endpoint.method)
        logger.info("URL base: %s", url)
        logger.info("Parâmetros enviados: %s", endpoint.params)
        if endpoint.json_body:
            logger.info("Body JSON: %s", endpoint.json_body)
        logger.info("Headers enviados: %s", {k: v for k, v in headers.items() if k not in ['Authorization']})  # Não logar token completo
        
        # Fazer requisição GET ou POST conforme configurado
        if endpoint.method == 'POST':
            headers['Content-Type'] = 'application/json'
            response = self._session.post(url=url, headers=headers, params=endpoint.params, json=endpoint.json_body)
        else:
            response = self._session.get(url=url, headers=headers, params=endpoint.params)
        
        # Log da URL final após a requisição (com parâmetros codificados)
        logger.info("URL completa da requisição: %s", response.request.url)
        logger.info("Status Code: %s", response.status_code)

        if response.status_code != 200:
            error_msg = response.text
            logger.error(
                "Requisição à API falhou: %s", 
                response.status_code
            )
            logger.error("Resposta completa: %s", error_msg)
            
            # Se for POST e falhar, tentar fazer GET como fallback
            if endpoint.method == 'POST' and endpoint.label in ['extranet_treinamentos_pessoa', 'extranet_treinamentos_pdv']:
                logger.warning(
                    "⚠️ POST falhou com erro 500!\n"
                    "  Tentando fazer GET como fallback...\n"
                    "  ⚠️ ATENÇÃO: O GET retorna arquivos já existentes/cacheados.\n"
                    "  O arquivo baixado pode não corresponder à data solicitada!"
                )
                get_response = self._session.get(url=url, headers=headers, params=endpoint.params)
                
                if get_response.status_code == 200:
                    logger.warning("GET bem-sucedido, mas usando arquivos existentes (não gerando novo arquivo).")
                    response = get_response
                else:
                    raise Exception(f"Requisição à API falhou: {response.status_code} - {error_msg[:200]}")
            else:
                raise Exception(f"Requisição à API falhou: {response.status_code} - {error_msg[:200]}")

        # Verificar resposta JSON para debug (especialmente para extranet_treinamentos)
        response_json = response.json()
        
        # Se for POST e a resposta contiver messageId, significa que o arquivo está sendo gerado
        # Nesse caso, precisamos fazer um GET para obter a lista de arquivos disponíveis
        if endpoint.method == 'POST' and endpoint.label in ['extranet_treinamentos_pessoa', 'extranet_treinamentos_pdv']:
            if 'data' in response_json and 'messageId' in response_json.get('data', {}):
                message_id = response_json['data'].get('messageId')
                logger.info(f"Arquivo está sendo gerado. messageId: {message_id}")
                logger.info("Aguardando alguns segundos e verificando novamente...")
                
                # Aguardar alguns segundos para o arquivo ser gerado
                time.sleep(5)
                
                # Fazer GET para obter a lista de arquivos disponíveis
                logger.info("Fazendo GET para obter lista de arquivos disponíveis...")
                get_response = self._session.get(url=url, headers=headers, params=endpoint.params)
                
                if get_response.status_code != 200:
                    logger.error(f"Erro ao obter lista de arquivos: {get_response.status_code}")
                    raise Exception(f"Erro ao obter lista de arquivos: {get_response.status_code}")
                
                response_json = get_response.json()
        
        if endpoint.label in ['extranet_treinamentos_pessoa', 'extranet_treinamentos_pdv']:
            if 'data' in response_json:
                # Verificar se data é uma lista (GET) ou um objeto com messageId (POST)
                if isinstance(response_json['data'], list) and len(response_json['data']) > 0:
                    data_list = response_json['data']
                    logger.info(f"Resposta da API: {len(data_list)} arquivo(s) disponível(is)")

                    # Log de todos os arquivos disponíveis
                    expected_start = endpoint.params.get('startCurrentDate')
                    expected_end = endpoint.params.get('endCurrentDate')
                    logger.info(f"Data solicitada: {expected_start} a {expected_end}")
                    logger.info("Arquivos disponíveis na resposta:")

                    arquivo_correto_encontrado = False
                    arquivo_em_geracao = False
                    for idx, item in enumerate(data_list):
                        filters = item.get('filters', {})
                        file_start = filters.get('startCurrentDate')
                        file_end = filters.get('endCurrentDate')
                        file_name = item.get('fileName', '')
                        status = item.get('status', '')
                        created_on = item.get('createdOn', '')

                        corresponde = (file_start == expected_start and file_end == expected_end)
                        if corresponde:
                            arquivo_correto_encontrado = True
                            logger.info(f"  [{idx+1}] ✓ {file_name} - {file_start} a {file_end} (CORRESPONDE, status: {status})")
                            if created_on:
                                logger.info(f"      Gerado em: {created_on}")
                        else:
                            # Verificar se há arquivo sendo gerado para a data solicitada
                            if status and status != 'CONCLUIDO':
                                arquivo_em_geracao = True
                                logger.info(f"  [{idx+1}] ⏳ {file_name} - {file_start} a {file_end} (status: {status} - EM GERAÇÃO)")
                            else:
                                logger.info(f"  [{idx+1}]   {file_name} - {file_start} a {file_end} (status: {status})")

                    if not arquivo_correto_encontrado:
                        if arquivo_em_geracao:
                            logger.warning(
                                f"⚠️ ATENÇÃO: Arquivo está sendo gerado, mas ainda não está disponível!\n"
                                f"  Solicitado: {expected_start} a {expected_end}\n"
                                f"  A API pode estar processando a requisição de forma assíncrona.\n"
                                f"  Será usado o arquivo mais próximo disponível."
                            )
                        else:
                            logger.error(
                                f"❌ ERRO: Nenhum arquivo encontrado com as datas solicitadas!\n"
                                f"  ⚠️ SOLICITADO: {expected_start} a {expected_end}\n"
                                f"  📋 A API retornou {len(data_list)} arquivo(s), mas nenhum corresponde às datas solicitadas.\n"
                                f"  \n"
                                f"  🔍 Possíveis causas:\n"
                                f"  - O POST falhou e estamos usando GET como fallback (arquivos já existentes)\n"
                                f"  - A data solicitada não existe ou não está disponível\n"
                                f"  - A API não gera arquivos automaticamente para datas passadas\n"
                                f"  - O arquivo foi gerado anteriormente no frontend com outra data\n"
                                f"  \n"
                                f"  ⚠️ ATENÇÃO: Será usado o arquivo mais próximo disponível, que pode ter dados de outra data!\n"
                                f"  💡 Recomendação: Verifique se o arquivo baixado corresponde à data solicitada."
                            )

        logger.debug("URL de download obtida com sucesso")
        return endpoint.json_get_method(response_json)

    def download_file(self, url: str, filepath: Path) -> None:
        """
        Realiza o download de um arquivo e salva localmente

        Args:
            url: URL completa para download do arquivo
            filepath: Caminho completo (com nome do arquivo) onde será salvo

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro de permissão
        """
        logger.info("Fazendo download do arquivo: %s", url)
        if not self._session:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
        
        # Garantir que o diretório existe
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            response = self._session.get(url)
            response.raise_for_status()  # Levanta um HTTPError para status de erro (4xx ou 5xx)
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            logger.info("Download concluído - Tamanho: %d bytes - Caminho: %s", filepath.stat().st_size, filepath)
        except HTTPError as e:
            logger.error(
                f"Erro HTTP ao baixar o arquivo: {e.response.status_code} - {e.response.reason}\n"
                f"URL: {url}\n"
                f"Resposta: {e.response.text[:500]}"
            )
            raise Exception(f"Erro HTTP ao baixar o arquivo: {e.response.status_code} - {e.response.reason}") from e
        except RequestException as e:
            logger.error(f"Erro de rede ou HTTP ao baixar o arquivo: {e}")
            raise
        except PermissionError as e:
            logger.error(
                "Erro de permissão ao salvar arquivo: %s\n"
                "Possíveis causas:\n"
                "  - O arquivo está aberto em outro programa (Excel, etc.)\n"
                "  - Falta de permissão de escrita no diretório\n"
                "  - O arquivo está bloqueado pelo sistema\n"
                "Solução: Feche o arquivo se estiver aberto e tente novamente.",
                filepath
            )
            raise Exception(f"Erro de permissão ao salvar arquivo: {filepath}. Verifique se o arquivo está aberto em outro programa.") from e

    def download_from_endpoint(self, endpoint: Endpoint, savepath: Path) -> None:
        """
        Fluxo completo para download de dados de um endpoint

        Args:
            endpoint: Endpoint configurado com os parâmetros necessários
            savepath: Diretório onde o arquivo será salvo

        Raises:
            Exception: Se o cliente não estiver autenticado ou ocorrer erro no download
        """
        logger.info("Iniciando download de dados para: %s", endpoint.label)
        if not self._authenticator:
            raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")

        # Obter URL de download
        download_url = self.fetch_download_url(endpoint)

        # Garantir que o diretório existe
        os.makedirs(savepath, exist_ok=True)
        if endpoint.filename:
            filename = endpoint.filename
        else:
            filename = generate_unique_filename(basename=endpoint.label)
        filepath = savepath/filename

        # Executar download
        self.download_file(download_url, filepath)

        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            logger.info(
                "Download concluído - Tamanho: %s bytes - Caminho: %s",
                os.path.getsize(filepath),
                filepath
            )
        else:
            logger.error("Falha no download do arquivo - Caminho: %s", filepath)
