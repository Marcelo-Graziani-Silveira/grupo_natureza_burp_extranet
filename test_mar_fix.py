#!/usr/bin/env python3
"""
Teste simples para verificar se a correção do payload funcionou
"""
import os
import sys
from pathlib import Path

# Adiciona o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from extranet.mar_client import MARClient
from utils.logger import setup_logger

logger = setup_logger(__name__)

def test_mar_report():
    """Teste simples do relatório MAR"""
    try:
        # Configurações
        username = "lucas.neris"
        password = "Shiro1512#"
        store_codes = [23259]  # Apenas uma loja para teste
        
        # Inicializar cliente
        logger.info("Inicializando cliente...")
        client = MARClient()
        
        # Autenticar
        logger.info("Realizando autenticação...")
        client.authenticate(username, password)
        logger.info("Autenticação bem-sucedida!")
        
        # Testar apenas criação do relatório
        logger.info("Testando criação do relatório...")
        request_id = client.create_report_only(store_codes, cp_id="10145")
        logger.info(f"Relatório criado com sucesso! RequestId: {request_id}")
        
        return True
        
    except Exception as e:
        logger.exception(f"Erro no teste: {e}")
        return False

if __name__ == "__main__":
    success = test_mar_report()
    if success:
        print("✅ Teste passou! O payload está correto.")
    else:
        print("❌ Teste falhou. Verifique os logs acima.") 