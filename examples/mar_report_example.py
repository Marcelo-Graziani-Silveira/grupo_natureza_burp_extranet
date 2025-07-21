"""
Exemplo de uso do cliente de relatórios de Reposição MAR
"""
import os
from pathlib import Path
from extranet.mar_client import MARClient
from utils.logger import setup_logger

logger = setup_logger(__name__)

def main():
    """
    Exemplo completo de uso do cliente de relatórios MAR
    """
    # Configurações
    username = os.getenv("EXTRANET_USERNAME", "lucas.neris")
    password = os.getenv("EXTRANET_PASSWORD", "Shiro1512#")
    
    # Lista de lojas do exemplo (baseada no arquivo reposicao_mar.md)
    store_codes = [
        23259
        # 23259, 910030, 22241, 22455, 13050, 5668, 13045, 22013, 22001, 22012,
        # 21002, 22011, 17318, 14618, 13401, 35779, 13837, 13841, 35777, 14226,
        # 35780, 900858, 35774, 35775, 35776, 20040, 20041, 8033, 7731, 8032,
        # 4335, 4336, 4338, 4339, 5959, 7444, 6058, 12425, 12446, 12529, 12535,
        # 12762, 12763, 12921, 910235, 22242, 23092, 22628, 22015, 22014, 13765,
        # 21825, 18870, 20022, 21302, 21344
    ]
    
    # Diretório para salvar os relatórios
    output_dir = Path("downloads/mar_reports")
    
    try:
        # 1. Inicializar cliente
        logger.info("Inicializando cliente de relatórios MAR")
        client = MARClient()
        
        # 2. Autenticar
        logger.info("Realizando autenticação...")
        token_data = client.authenticate(username, password)
        logger.info("Autenticação bem-sucedida!")
        
        # 3. Gerar relatório completo (cria, aguarda e baixa)
        logger.info("Gerando relatório completo...")
        save_path = output_dir / "relatorio_reposicao_mar.xlsx"
        
        file_path = client.generate_report(
            store_codes=store_codes,
            save_path=save_path,
            cp_id="10145"
        )
        
        logger.info(f"Relatório gerado com sucesso: {file_path}")
        
        # 4. Exemplo alternativo: criar relatório e verificar status separadamente
        logger.info("Exemplo: Criando relatório e verificando status separadamente...")
        
        # Criar relatório
        request_id = client.create_report_only(store_codes, cp_id="10145")
        logger.info(f"Relatório criado com ID: {request_id}")
        
        # Verificar status
        status_data = client.check_report_status(request_id)
        logger.info(f"Status atual: {status_data.get('status')}")
        
        # Se estiver pronto, baixar
        if status_data.get('status') == 'SUCCESS':
            download_path = output_dir / f"relatorio_{request_id}.xlsx"
            downloaded_file = client.download_existing_report(request_id, download_path)
            logger.info(f"Relatório baixado: {downloaded_file}")
        
    except Exception as e:
        logger.exception(f"Erro durante execução: {e}")
        raise

if __name__ == "__main__":
    main() 