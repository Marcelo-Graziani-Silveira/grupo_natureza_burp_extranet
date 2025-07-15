"""
Exemplo real de uso do sistema Extranet refatorado
Baseado no bot loja_digital/extract.py mas usando a nova arquitetura
"""
from extranet.client import ExtranetClient
from extranet.endpoints import Endpoint
from utils.path import get_login_from_json, get_download_paths

def main():
    """Função principal que executa o download real"""
    print("=== Sistema Extranet - Download Real ===")
    
    try:
        # Obter credenciais
        print("Obtendo credenciais...")
        creds = get_login_from_json(filename_in_credpath='login_extranet.json')
        print(f"Usuário: {creds['user']}")
        
        # Obter caminhos de download
        print("Configurando caminhos...")
        paths = get_download_paths(
            subdirname='bot_loja_digital',
            extradirs=['rawdata_hist', 'tratado_hist']
        )
        savepath = paths['rawdata']
        
        # 4. Criar cliente e autenticar
        client = ExtranetClient()
        client.authenticate(creds['user'], creds['password'])
        
        endpoint_loja_digital = Endpoint(
            label = "loja_digital",
            route = "performance-indicators",
            params = {
                "aggregation":"pdv",
                "orderBy":"customerReferred",
                "order":"DESC",
                "numPage":"1",
                "numRows":"7",
                "years":"2025",
                "pillars":"Todos",
                "startCurrentDate":"2025-07-01",
                "endCurrentDate":"2025-07-07",
                "startPreviousDate":"2024-07-02",
                "endPreviousDate":"2024-07-07",
                "calendarType":"calendar",
                "previousPeriodCycleType":"retail-year",
                "previousPeriodCalendarType":"retail-year",
                "hour":"00:00+-+23:00",
                "separationType":"businessDays",
                "download":"true"
            }
        )

        client.download_from_endpoint(endpoint=endpoint_loja_digital, savepath=savepath)
            
    except FileNotFoundError as e:
        print(f"Erro de configuração: {e}")
        
    except Exception as e:
        print(f"Erro durante execução: {e}")
        print(f"Tipo de erro: {type(e).__name__}")


if __name__ == "__main__":
    main()
