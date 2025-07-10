"""
Utilitários para o sistema Extranet
"""
import os
import secrets
import hashlib
import base64
from typing import Tuple

def generate_pkce() -> Tuple[str, str]:
    """
    Gera code_verifier e code_challenge para PKCE
    
    Returns:
        Tuple[str, str]: (code_verifier, code_challenge)
    """
    code_verifier = secrets.token_urlsafe(32)
    code_challenge = base64.urlsafe_b64encode(
        hashlib.sha256(code_verifier.encode()).digest()
    ).rstrip(b'=').decode()
    return code_verifier, code_challenge

def ensure_directory(path: str) -> str:
    """
    Garante que o diretório existe, criando se necessário
    
    Args:
        path: Caminho do diretório
        
    Returns:
        str: Caminho do diretório
    """
    os.makedirs(path, exist_ok=True)
    return path

def get_save_path(directory: str, filename: str = "download.xlsx") -> str:
    """
    Gera caminho completo para salvar arquivo
    
    Args:
        directory: Diretório base
        filename: Nome do arquivo
        
    Returns:
        str: Caminho completo do arquivo
    """
    return os.path.join(directory, filename) 