from _Modulo_natureza import config as c
from _Modulo_natureza.config import get_login_extranet_params
import os
import requests
import re
import secrets
import hashlib
import base64
from urllib.parse import urlparse, parse_qs

# PKCE Utilities (Independent)
def generate_pkce():
    code_verifier = secrets.token_urlsafe(32)
    code_challenge = base64.urlsafe_b64encode(
        hashlib.sha256(code_verifier.encode()).digest()
    ).rstrip(b'=').decode()
    return code_verifier, code_challenge

# URL Builder (Pure Logic)
class ResourceLocator:
    def __init__(self, config):
        self.config = config
        self.verifier, self.challenge = generate_pkce()

    def get_auth_url(self):
        return (
            f"{self.config['base_url']}/oauth2/v2.0/authorize"
            f"?p=B2C_1A_JIT_SIGNUPORSIGNIN_FEDCORP_APIGEE_PRD"
            f"&client_id={self.config['client_id']}"
            f"&redirect_uri={self.config['redirect_url']}"
            f"&response_type=code"
            f"&scope=openid%20email%20https%3A%2F%2Fgboticariob2c.onmicrosoft.com%2F{self.config['resource_id']}%2Fextranet.api%20offline_access"
            f"&code_challenge={self.challenge}"
            f"&code_challenge_method=S256"
            f"&response_mode=query"
        )

    def get_login_url(self, state_value: str):
        return (
            f"{self.config['base_url']}/{self.config['apigee']}" 
            f"/SelfAsserted?tx={state_value}&p={self.config['apigee']}"
        )

    def get_location_url(self, state_value: str, csrf_token: str):
        return (
            f"{self.config['base_url']}/{self.config['apigee']}"
            f"/api/CombinedSigninAndSignup/confirmed?rememberMe=false"
            f"&csrf_token={csrf_token}&tx=StateProperties={state_value}"
            f"&p={self.config['apigee']}"
        )

    def get_token_url(self):
        return f"{self.config['base_url']}/oauth2/v2.0/token?p={self.config['apigee']}"

# Authentication Service (Single Responsibility)
class AuthService:
    def __init__(self, session: requests.Session, locator: ResourceLocator):
        self.session = session
        self.locator = locator

    def fetch_state_token(self, auth_url: str) -> str:
        response = self.session.get(auth_url, headers=self.locator.config['headers'])
        state_match = re.search(r'"transId":"(StateProperties=[^"]+)"', response.text)
        if not state_match:
            raise Exception("StateProperties não encontrado")
        return state_match.group(1)

    def submit_credentials(self, login_url: str, username: str, password: str):
        response = self.session.post(
            url=login_url,
            headers={
                'X-Csrf-Token': self.session.cookies.get('x-ms-cpim-csrf', ''),
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'X-Requested-With': 'XMLHttpRequest',
                'Origin': 'https://login.extranet.grupoboticario.com.br',
                'Referer': self.locator.get_auth_url(),
                'User-Agent': self.locator.config['headers']['User-Agent'],
            },
            data={
                'request_type': 'RESPONSE',
                'signInName': username,
                'password': password
            }
        )
        if not (response.status_code == 200 and '"status":"200"' in response.text):
            raise Exception("Falha na autenticação")

    def get_auth_code(self, location_url: str) -> str:
        response = self.session.get(location_url, allow_redirects=False)
        location = response.headers['Location']
        return parse_qs(urlparse(location).query)['code'][0]

    def exchange_for_token(self, auth_code: str) -> dict:
        response = self.session.post(
            url=self.locator.get_token_url(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                'client_id': self.locator.config['client_id'],
                'code': auth_code,
                'redirect_uri': self.locator.config['redirect_url'],
                'code_verifier': self.locator.verifier,
                'grant_type': 'authorization_code'
            }
        )
        if response.status_code != 200:
            raise Exception("Falha ao obter token de acesso")
        return response.json()

# API Client (Decoupled from authentication)
class APIClient:
    X_API_KEY = "sAO3i5LOxf8qQ4BfPcmf6COSTGSnUIR1k8dpskQ7"
    DOWNLOAD_URL = (
        "https://gi-lojadigital.prd.franqueado.grupoboticario.digital/performance-indicators"
        "?aggregation=pdv&orderBy=customerReferred&order=DESC&numPage=1&numRows=7&years=2025"
        "&pillars=Todos&startCurrentDate=2025-07-01&endCurrentDate=2025-07-07"
        "&startPreviousDate=2024-07-02&endPreviousDate=2024-07-07"
        "&calendarType=calendar&previousPeriodCycleType=retail-year"
        "&previousPeriodCalendarType=retail-year&hour=00:00+-+23:00"
        "&separationType=businessDays&download=true"
    )

    def __init__(self, session: requests.Session, access_token: str):
        self.session = session
        self.access_token = access_token

    def fetch_download_url(self) -> str:
        response = self.session.get(
            self.DOWNLOAD_URL,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "X-Api-Key": self.X_API_KEY,
            }
        )
        if response.status_code != 200:
            raise Exception("Falha ao obter URL de download")
        return response.json()['data']

    def download_file(self, url: str, save_path: str):
        response = self.session.get(url, stream=True)
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

# Orchestrator (High-level workflow)
class AuthOrchestrator:
    def __init__(self, locator: ResourceLocator):
        self.locator = locator
        self.session = requests.Session()

    def authenticate(self, username: str, password: str) -> tuple:
        auth_service = AuthService(self.session, self.locator)
        
        # Step 1: Get state token
        auth_url = self.locator.get_auth_url()
        state_value = auth_service.fetch_state_token(auth_url)
        
        # Step 2: Submit credentials
        login_url = self.locator.get_login_url(state_value)
        auth_service.submit_credentials(login_url, username, password)
        
        # Step 3: Get auth code
        csrf_token = self.session.cookies['x-ms-cpim-csrf']
        location_url = self.locator.get_location_url(state_value, csrf_token)
        auth_code = auth_service.get_auth_code(location_url)
        
        # Step 4: Exchange for tokens
        token_data = auth_service.exchange_for_token(auth_code)
        return token_data, self.session

# File Handler (Pure file operations)
class FileHandler:
    @staticmethod
    def ensure_directory(path: str):
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def get_save_path(directory: str, filename: str = "download.xlsx") -> str:
        return os.path.join(directory, filename)

# Main Workflow
def main():
    # Configuration
    CONFIG = {
        'base_url': 'https://login.extranet.grupoboticario.com.br/1e6392bd-5377-48f0-9a8e-467f5b381b18',
        'redirect_url': 'https%3A%2F%2Fextranet.grupoboticario.com.br%2Fauth%2Fcallback',
        'apigee': 'B2C_1A_JIT_SignUpOrSignin_FedCorp_APIGEE_PRD',
        'client_id': "b3001e60-a8e0-4da8-82ba-c3a701405f08",
        'resource_id': "a6cd4fe6-3d71-455a-b99d-f458a07cc0d1",
        'headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US',
            'Accept-Encoding': 'gzip, deflate, br',
        }
    }

    # Get credentials
    creds = get_login_extranet_params()
    
    # Authentication flow
    locator = ResourceLocator(CONFIG)
    orchestrator = AuthOrchestrator(locator)
    token_data, session = orchestrator.authenticate(creds['user'], creds['password'])
    
    # File download flow
    api_client = APIClient(session, token_data['access_token'])
    download_url = api_client.fetch_download_url()
    
    # Save file
    save_dir = FileHandler.ensure_directory(
        c.get_file_path(os.path.join(os.path.dirname(__file__), 'path.json'))['rawdata']
    )
    save_path = FileHandler.get_save_path(save_dir)
    api_client.download_file(download_url, save_path)
    
    print(f"Arquivo baixado com sucesso em: {save_path}")

if __name__ == "__main__":
    main()
