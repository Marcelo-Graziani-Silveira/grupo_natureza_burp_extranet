import os
from pathlib import Path
from extranet.mar_client import MARClient
from utils.logger import setup_logger
from utils.path import setup_download_paths

logger = setup_logger(__name__)

def extract():
    """
    Extração de relatórios MAR STOCK
    """
    # Lista de lojas para teste
    store_codes_lojas = [23259, 910030, 22241, 22455, 13050, 5668, 13045, 22013, 22001, 22012, 21002, 22011, 17318, 14618, 13401, 35779, 13837, 13841, 35777, 14226, 35780, 900858, 35774, 35775, 35776, 
                        20040, 20041, 8033, 7731, 8032, 4335, 4336, 4338, 4339, 5959, 7444, 6058, 12425, 12446, 12529, 12535, 12762, 12763, 12921, 910235]
    store_codes_vd = [22242,23092,22628,22015,22014,13765,21825,18870,20022,21302,21344]
    
    # Diretório para salvar os relatórios
    output_dir = setup_download_paths(subdirname='mar_estoque', extradirs=['rawdata_lojas', 'rawdata_vd'])['rawdata']
    
    try:
        # 1. Inicializar cliente
        logger.info("Inicializando cliente de relatórios MAR")
        client = MARClient()
        
        # 2. Autenticar
        logger.info("Realizando autenticação...")
        token_data = client.authenticate()
        logger.info("Autenticação bem-sucedida!")
        
        # 3. Gerar relatório STOCK
        logger.info("=" * 50)
        logger.info("Relatório STOCK (Estoque)")
        logger.info("=" * 50)
        
        stock_save_path = output_dir / "relatorio_estoque_stock_lojas.zip"
        
        stock_file_path_lojas = client.generate_report(
            store_codes=store_codes_lojas,
            save_path=stock_save_path,
            report_type="STOCK",
            cp_id="10145",
            file_type="CSV",
            user_name="LUCAS GABRIEL DA SILVA NERIS"
        )
        logger.info(f"Relatório STOCK gerado com sucesso: {stock_file_path_lojas}")
        
        stock_save_path = output_dir / "relatorio_estoque_stock_vd.zip"
        
        stock_file_path_vd = client.generate_report(
            store_codes=store_codes_vd,
            save_path=stock_save_path,
            report_type="STOCK",
            cp_id="10145",
            file_type="CSV",
            user_name="LUCAS GABRIEL DA SILVA NERIS"
        )

        logger.info(f"Relatório STOCK gerado com sucesso: {stock_file_path_vd}")
        
    except Exception as e:
        logger.exception(f"Erro durante execução: {e}")
        raise

if __name__ == "__main__":
    extract() 