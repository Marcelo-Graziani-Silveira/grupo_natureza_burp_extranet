import os
from utils.path import get_path_json, get_login_extranet
from extranet.auth import ResourceLocator, AuthOrchestrator, APIClient, FileHandler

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
    creds = get_login_extranet()
    
    # Authentication flow
    locator = ResourceLocator(CONFIG)
    orchestrator = AuthOrchestrator(locator)
    token_data, session = orchestrator.authenticate(creds['user'], creds['password'])
    
    # File download flow
    api_client = APIClient(session, token_data['access_token'])
    download_url = api_client.fetch_download_url()
    
    # Save file
    save_dir = FileHandler.ensure_directory(
        get_path_json(os.path.join(os.path.dirname(__file__), 'path.json'))['rawdata']
    )
    save_path = FileHandler.get_save_path(save_dir)
    api_client.download_file(download_url, save_path)
    
    print(f"Arquivo baixado com sucesso em: {save_path}")

if __name__ == "__main__":
    main()
