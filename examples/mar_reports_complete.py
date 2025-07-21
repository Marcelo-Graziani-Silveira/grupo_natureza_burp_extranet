"""
Exemplo completo de uso dos relatórios MAR (SEM e STOCK)
"""
import os
from pathlib import Path
from extranet.mar_client import MARClient
from utils.logger import setup_logger

logger = setup_logger(__name__)

def main():
    """
    Exemplo completo de uso dos relatórios MAR
    """
    # Configurações
    username = os.getenv("EXTRANET_USERNAME", "lucas.neris")
    password = os.getenv("EXTRANET_PASSWORD", "Shiro1512#")
    
    # Lista de lojas para teste
    store_codes = [5668]  # Uma loja para teste
    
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
        
        # 3. Exemplo 1: Relatório SEM (Reposição)
        logger.info("=" * 50)
        logger.info("EXEMPLO 1: Relatório SEM (Reposição)")
        logger.info("=" * 50)
        
        sem_save_path = output_dir / "relatorio_reposicao_sem.xlsx"
        
        sem_file_path = client.generate_report(
            store_codes=store_codes,
            save_path=sem_save_path,
            report_type="SEM",
            cp_id="10145",
            file_type="XLSX"
        )
        
        logger.info(f"Relatório SEM gerado com sucesso: {sem_file_path}")
        
        # 4. Exemplo 2: Relatório STOCK (Estoque)
        logger.info("=" * 50)
        logger.info("EXEMPLO 2: Relatório STOCK (Estoque)")
        logger.info("=" * 50)
        
        stock_save_path = output_dir / "relatorio_estoque_stock.csv"
        
        stock_file_path = client.generate_report(
            store_codes=store_codes,
            save_path=stock_save_path,
            report_type="STOCK",
            cp_id="10145",
            file_type="CSV",
            user_name="LUCAS GABRIEL DA SILVA NERIS"
        )
        
        logger.info(f"Relatório STOCK gerado com sucesso: {stock_file_path}")
        
        # 5. Exemplo 3: Criar relatórios separadamente
        logger.info("=" * 50)
        logger.info("EXEMPLO 3: Criar relatórios separadamente")
        logger.info("=" * 50)
        
        # Criar relatório SEM
        sem_request_id = client.create_report_only(
            store_codes=store_codes,
            report_type="SEM",
            cp_id="10145",
            file_type="XLSX"
        )
        logger.info(f"Relatório SEM criado com ID: {sem_request_id}")
        
        # Verificar status SEM
        sem_status = client.check_report_status(sem_request_id, "SEM")
        logger.info(f"Status do relatório SEM: {sem_status.get('status')}")
        
        # Criar relatório STOCK
        stock_request_id = client.create_report_only(
            store_codes=store_codes,
            report_type="STOCK",
            cp_id="10145",
            file_type="CSV",
            user_name="LUCAS GABRIEL DA SILVA NERIS"
        )
        logger.info(f"Relatório STOCK criado com ID: {stock_request_id}")
        
        # Verificar status STOCK
        stock_status = client.check_report_status(stock_request_id, "STOCK")
        logger.info(f"Status do relatório STOCK: {stock_status.get('status')}")
        
        logger.info("=" * 50)
        logger.info("EXEMPLOS CONCLUÍDOS COM SUCESSO!")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.exception(f"Erro durante execução: {e}")
        raise

if __name__ == "__main__":
    main() 