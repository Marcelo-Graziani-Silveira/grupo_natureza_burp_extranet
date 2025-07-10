"""
Exemplo real de uso do sistema Extranet refatorado
Baseado no bot loja_digital/extract.py mas usando a nova arquitetura
"""
import os
import json
from pathlib import Path
from extranet import ExtranetClient
from extranet.config import ExtranetConfig


def get_credentials_path():
    """Obtém o caminho das credenciais baseado no sistema operacional"""
    if os.name == 'nt':  # Windows
        base_dir = os.getenv('LOCALAPPDATA', os.path.expanduser('~'))
    else:  # Unix-like
        base_dir = os.getenv('HOME', os.path.expanduser('~'))
    
    return Path(base_dir) / ".rpas_natureza_creds"


def get_login_extranet():
    """Obtém as credenciais de login do Extranet"""
    creds_path = get_credentials_path() / "login_extranet.json"
    
    if not creds_path.exists():
        raise FileNotFoundError(
            f"Arquivo de credenciais não encontrado: {creds_path}\n"
            "Crie o arquivo com o formato: {\"user\": \"seu_usuario\", \"password\": \"sua_senha\"}"
        )
    
    with open(creds_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_download_paths():
    """Obtém os caminhos de download baseados no sistema operacional"""
    if os.name == 'nt':  # Windows
        base_dir = os.getenv('LOCALAPPDATA', os.path.expanduser('~'))
    else:  # Unix-like
        base_dir = os.getenv('HOME', os.path.expanduser('~'))
    
    data_base = Path(base_dir) / ".rpas_natureza_data" / "bot_extranet_loja_digital"
    
    return {
        "rawdata": data_base / "rawdata",
        "tratado": data_base / "tratado",
        "download": data_base / "download",
        "rawdata_hist": data_base / "rawdata_hist",
        "tratado_hist": data_base / "tratado_hist"
    }


def configure_extranet():
    """Configura o sistema Extranet com as configurações reais"""
    # Configurações reais baseadas no bot original
    ExtranetConfig.BASE_URL = 'https://login.extranet.grupoboticario.com.br/1e6392bd-5377-48f0-9a8e-467f5b381b18'
    ExtranetConfig.REDIRECT_URL = 'https%3A%2F%2Fextranet.grupoboticario.com.br%2Fauth%2Fcallback'
    ExtranetConfig.APIGEE = 'B2C_1A_JIT_SignUpOrSignin_FedCorp_APIGEE_PRD'
    ExtranetConfig.CLIENT_ID = "b3001e60-a8e0-4da8-82ba-c3a701405f08"
    ExtranetConfig.RESOURCE_ID = "a6cd4fe6-3d71-455a-b99d-f458a07cc0d1"
    ExtranetConfig.DEFAULT_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US',
        'Accept-Encoding': 'gzip, deflate, br',
    }


def main():
    """Função principal que executa o download real"""
    print("=== Sistema Extranet - Download Real ===")
    
    try:
        # 1. Configurar sistema
        print("1. Configurando sistema...")
        configure_extranet()
        
        # 2. Obter credenciais
        print("2. Obtendo credenciais...")
        creds = get_login_extranet()
        print(f"   Usuário: {creds['user']}")
        
        # 3. Obter caminhos de download
        print("3. Configurando caminhos...")
        paths = get_download_paths()
        
        # Garantir que o diretório de download existe
        paths['rawdata'].mkdir(parents=True, exist_ok=True)
        print(f"   Diretório de download: {paths['rawdata']}")
        
        # 4. Criar cliente e autenticar
        print("4. Autenticando...")
        client = ExtranetClient()
        token_data = client.authenticate(creds['user'], creds['password'])
        print(f"   Autenticação bem-sucedida! Token expira em: {token_data.get('expires_in', 'N/A')}s")
        
        # 5. Fazer download dos indicadores de performance
        print("5. Fazendo download dos indicadores de performance...")
        save_path = client.download_performance_indicators(
            save_directory=str(paths['rawdata']),
            filename="performance_indicators.xlsx",
            # Parâmetros baseados no bot original
            aggregation="pdv",
            orderBy="customerReferred",
            order="DESC",
            numPage="1",
            numRows="7",
            years="2025",
            pillars="Todos",
            startCurrentDate="2025-07-01",
            endCurrentDate="2025-07-07",
            startPreviousDate="2024-07-02",
            endPreviousDate="2024-07-07",
            calendarType="calendar",
            previousPeriodCycleType="retail-year",
            previousPeriodCalendarType="retail-year",
            hour="00:00+-+23:00",
            separationType="businessDays",
            download="true"
        )
        
        print(f"✅ Download concluído com sucesso!")
        print(f"   Arquivo salvo em: {save_path}")
        print(f"   Tamanho do arquivo: {os.path.getsize(save_path)} bytes")
        
        # 6. Verificar se o arquivo foi baixado corretamente
        if os.path.exists(save_path) and os.path.getsize(save_path) > 0:
            print("✅ Arquivo verificado e válido!")
        else:
            print("❌ Erro: Arquivo não foi baixado corretamente")
            
    except FileNotFoundError as e:
        print(f"❌ Erro de configuração: {e}")
        print("\nPara resolver:")
        print("1. Crie o arquivo de credenciais em:")
        print(f"   {get_credentials_path() / 'login_extranet.json'}")
        print("2. Use o formato: {\"user\": \"seu_usuario\", \"password\": \"sua_senha\"}")
        
    except Exception as e:
        print(f"❌ Erro durante execução: {e}")
        print(f"   Tipo de erro: {type(e).__name__}")


if __name__ == "__main__":
    main()