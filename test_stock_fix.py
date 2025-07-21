#!/usr/bin/env python3
"""
Teste específico para relatório STOCK após correções
"""
import os
import sys
from pathlib import Path

# Adiciona o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from extranet.mar_client import MARClient
from utils.logger import setup_logger

logger = setup_logger(__name__)

def test_stock_report():
    """Teste específico do relatório STOCK"""
    try:
        # Configurações
        username = "lucas.neris"
        password = "Shiro1512#"
        store_codes = [5668]  # Uma loja para teste
        
        # Inicializar cliente
        logger.info("Inicializando cliente...")
        client = MARClient()
        
        # Autenticar
        logger.info("Realizando autenticação...")
        client.authenticate(username, password)
        logger.info("Autenticação bem-sucedida!")
        
        # Teste: Relatório STOCK
        logger.info("=" * 50)
        logger.info("TESTE: Relatório STOCK (Estoque)")
        logger.info("=" * 50)
        
        try:
            stock_request_id = client.create_report_only(
                store_codes=store_codes,
                report_type="STOCK",
                cp_id="10145",
                file_type="CSV",
                user_name="LUCAS GABRIEL DA SILVA NERIS"
            )
            logger.info(f"✅ Relatório STOCK criado com sucesso! RequestId: {stock_request_id}")
            
            # Verificar status
            stock_status = client.check_report_status(stock_request_id, "STOCK")
            logger.info(f"Status do relatório STOCK: {stock_status.get('status')}")
            
            logger.info("=" * 50)
            logger.info("✅ TESTE STOCK PASSOU!")
            logger.info("=" * 50)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro no relatório STOCK: {e}")
            return False
        
    except Exception as e:
        logger.exception(f"Erro no teste: {e}")
        return False

if __name__ == "__main__":
    success = test_stock_report()
    if success:
        print("✅ Teste STOCK passou! O relatório está funcionando.")
    else:
        print("❌ Teste STOCK falhou. Verifique os logs acima.") 