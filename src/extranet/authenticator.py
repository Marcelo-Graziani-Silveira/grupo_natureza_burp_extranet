"""
Sistema de autenticação OAuth2 para Extranet
"""
import re
import requests
from urllib.parse import urlparse, parse_qs
from typing import Dict, Any, Tuple
from extranet.config import ExtranetConfig
from utils.crypto import generate_pkce

from utils.logger import setup_logger
logger = setup_logger(__name__)

class URLBuilder:
    """Construtor de URLs para o fluxo de autenticação OAuth2"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.verifier, self.challenge = generate_pkce()

    def get_auth_url(self) -> str:
        """Gera URL para solicitação de autorização OAuth2"""
        return (
            f"{self.config['base_url']}/oauth2/v2.0/authorize"
            f"?p={self.config['apigee']}"
            f"&client_id={self.config['client_id']}"
            f"&redirect_uri={self.config['redirect_url']}"
            f"&response_type=code"
            f"&scope=openid%20email%20https%3A%2F%2Fgboticariob2c.onmicrosoft.com%2F{self.config['resource_id']}%2Fextranet.api%20offline_access"
            f"&code_challenge={self.challenge}"
            f"&code_challenge_method=S256"
            f"&response_mode=query"
        )

    def get_login_url(self, state_value: str) -> str:
        """Gera URL para página de login"""
        return (
            f"{self.config['base_url']}/{self.config['apigee']}" 
            f"/SelfAsserted?tx={state_value}&p={self.config['apigee']}"
        )

    def get_location_url(self, state_value: str, csrf_token: str) -> str:
        """Gera URL para confirmação do login"""
        return (
            f"{self.config['base_url']}/{self.config['apigee']}"
            f"/api/CombinedSigninAndSignup/confirmed?rememberMe=false"
            f"&csrf_token={csrf_token}&tx=StateProperties={state_value}"
            f"&p={self.config['apigee']}"
        )

    def get_token_url(self) -> str:
        """Gera URL para endpoint de troca de tokens"""
        return f"{self.config['base_url']}/oauth2/v2.0/token?p={self.config['apigee']}"


class Authenticator:
    """Gerenciador do processo completo de autenticação OAuth2"""

    def __init__(self):
        self.config = ExtranetConfig.get_auth_config()
        self.url_builder = URLBuilder(self.config)
        self.session = requests.Session()

    def authenticate(self, username: str, password: str) -> Tuple[Dict[str, Any], requests.Session]:
        """
        Executa o fluxo completo de autenticação OAuth2

        Args:
            username: Nome de usuário para login
            password: Senha do usuário

        Returns:
            Tuple[Dict, Session]: Tupla contendo:
                - Dados do token de acesso (access_token, refresh_token, etc)
                - Sessão HTTP autenticada
        """
        logger.info("Iniciando processo de autenticação OAuth2")
        try:
            # Etapa 1: Obter token de estado
            auth_url = self.url_builder.get_auth_url()
            state_value = self._fetch_state_token(auth_url)
            logger.debug("Token de estado obtido: %s", state_value[:8] + "...")  # Token parcial

            # Etapa 2: Submeter credenciais
            login_url = self.url_builder.get_login_url(state_value)
            self._submit_credentials(login_url, username, password)
            logger.debug("Credenciais submetidas com sucesso")

            # Etapa 3: Obter código de autorização
            csrf_token = self.session.cookies['x-ms-cpim-csrf']
            location_url = self.url_builder.get_location_url(state_value, csrf_token)
            auth_code = self._get_auth_code(location_url)
            logger.debug("Código de autorização obtido")

            # Etapa 4: Trocar código por token
            token_data = self._exchange_for_token(auth_code)
            logger.info("Troca de token realizada com sucesso")
            return token_data, self.session
        except Exception as e:
            logger.exception("Falha no processo de autenticação: %s", e)
            raise

    def _fetch_state_token(self, auth_url: str) -> str:
        """Extrai o token de estado da resposta da requisição de autorização"""
        logger.debug("Buscando token de estado em: %s", auth_url)
        response = self.session.get(auth_url, headers=self.config['headers'])
        state_match = re.search(r'"transId":"(StateProperties=[^"]+)"', response.text)
        if not state_match:
            logger.error("StateProperties não encontrado na resposta")
            raise Exception("StateProperties não encontrado")
        return state_match.group(1)

    def _submit_credentials(self, login_url: str, username: str, password: str) -> None:
        """Envia as credenciais do usuário para autenticação"""
        logger.debug("Enviando credenciais para: %s", login_url)
        response = self.session.post(
            url=login_url,
            headers={
                'X-Csrf-Token': self.session.cookies.get('x-ms-cpim-csrf', ''),
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'X-Requested-With': 'XMLHttpRequest',
                'Origin': 'https://login.extranet.grupoboticario.com.br',
                'Referer': self.url_builder.get_auth_url(),
                'User-Agent': self.config['headers']['User-Agent'],
            },
            data={
                'request_type': 'RESPONSE',
                'signInName': username,
                'password': password
            }
        )
        if not (response.status_code == 200 and '"status":"200"' in response.text):
            logger.error("Falha na autenticação - Status: %s - Resposta: %s", 
                         response.status_code, response.text[:100])
            raise Exception("Falha na autenticação")

    def _get_auth_code(self, location_url: str) -> str:
        """Extrai o código de autorização da URL de redirecionamento"""
        logger.debug("Obtendo código de autorização de: %s", location_url)
        response = self.session.get(location_url, allow_redirects=False)
        location = response.headers['Location']
        return parse_qs(urlparse(location).query)['code'][0]

    def _exchange_for_token(self, auth_code: str) -> Dict[str, Any]:
        """Realiza a troca do código de autorização por tokens de acesso"""
        logger.debug("Realizando troca de código por token")
        response = self.session.post(
            url=self.url_builder.get_token_url(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                'client_id': self.config['client_id'],
                'code': auth_code,
                'redirect_uri': self.config['redirect_url'],
                'code_verifier': self.url_builder.verifier,
                'grant_type': 'authorization_code'
            }
        )
        if response.status_code != 200:
            logger.error("Falha na troca de token - Status: %s - Resposta: %s",
                         response.status_code, response.text[:100])
            raise Exception("Falha na troca de token")
        return response.json()
