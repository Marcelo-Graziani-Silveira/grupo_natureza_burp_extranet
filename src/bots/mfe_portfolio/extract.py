"""
Exemplo de uso do cliente MFE para relatórios de Portfolio
"""
from pathlib import Path
from extranet.mfe_client import MFEClient
from utils.path import get_creds_from_json, setup_download_paths

def extract():
    # 0. User params from json
    user_creds = get_creds_from_json(credfile='login_extranet.json')
    username = user_creds['user']
    password = user_creds['password']

    # Inicializar cliente
    client = MFEClient()

    try:
        # Autenticar
        print("Autenticando...")
        client.authenticate(username, password)
        print("Autenticação bem-sucedida!")

        # Exemplo 1: Gerar relatório completo (criar, aguardar e baixar)
        print("\n=== Gerar relatórios de portfolio completo ===")
        save_path = setup_download_paths(subdirname='mfe_portfolio')['rawdata']

        business_units = ['BOT', 'QDB', 'GKD', 'OUI']

        for business_unit in business_units:
            file_path = client.generate_portfolio_report(
                business_unit=business_unit,
                save_path=save_path/f'{business_unit}.csv',
                file_type="csv",
                channel="",
                cycle="",
                page=1,
                limit=30,
                order="cycleCode",
                sort="ASC"
            )
            print(f"Relatório baixado: {file_path}") 

    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    extract() 