import os
import json
from pathlib import Path
from typing import Dict, List
import time
import random
import string


def get_std_basepath() -> Path:
    base_dir = os.getenv('LOCALAPPDATA', os.path.expanduser('~'))
    os.makedirs(base_dir, exist_ok=True)
    return Path(base_dir)


def get_credentials_path() -> Path:
    """Obtém o caminho onde serão armazenados as credenciais baseado no sistema operacional"""
    credpath = os.getenv('CRED_PATH')
    if not credpath:
        credpath = get_std_basepath() / ".rpas_natureza_creds"
    credpath = Path(credpath)
    os.makedirs(credpath, exist_ok=True)
    return credpath


def get_data_path() -> Path:
    """Obtém o caminho para armazenamento de dados baseado no sistema operacional"""
    datapath = os.getenv('DATA_PATH')
    if not datapath:
        datapath = get_std_basepath() / ".rpas_natureza_data"
    datapath = Path(datapath)
    os.makedirs(datapath, exist_ok=True)
    return datapath


def get_login_from_json(credfile: str) -> Dict[str, str]:
    """Obtém as credenciais de login do Extranet a partir de um arquivo JSON"""
    creds_file = get_credentials_path() / credfile
    if not creds_file.exists():
        raise FileNotFoundError(
            f"Arquivo de credenciais não encontrado: {creds_file}\n"
            "Crie o arquivo com o formato: {\"user\": \"seu_usuario\", \"password\": \"sua_senha\"}"
        )
    with open(creds_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def setup_download_paths(subdirname: str, extradirs: List[str]) -> Dict[str, Path]:
    """
    Configura e retorna os caminhos de download baseados no sistema operacional

    Args:
        subdirname: Nome do subdiretório principal
        extradirs: Lista de diretórios adicionais a serem criados

    Returns:
        Dicionário com os caminhos criados
    """
    data_base = get_data_path() / subdirname
    dict_paths = {
        "rawdata": data_base / "rawdata",
        "tratado": data_base / "tratado",
        "download": data_base / "download",
    }
    for dirname in extradirs:
        dict_paths[dirname] = data_base / dirname
    for dirpath in dict_paths.values():
        os.makedirs(dirpath, exist_ok=True)
    return dict_paths


def generate_unique_filename(basename: str, extension: str = "csv") -> str:
    """
    Gera um nome de arquivo único contendo:
    - Nome base (ex: "relatorio_desempenho")
    - Timestamp atual (formato YYYY-MM-DD_HH-MM-SS)
    - ID aleatório de 6 caracteres (ex: "A3F9K2")

    Exemplo de saída: "relatorio_desempenho_2025-07-15_14-30-45_A3F9K2.csv"
    """
    # Obtém o timestamp atual no formato especificado
    timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")

    # Gera um ID aleatório de 6 caracteres (letras e dígitos)
    random_id = ''.join(
        random.choices(string.ascii_uppercase + string.digits, k=6)
    )

    # Combina todas as partes
    filename = f"{basename}_{timestamp}_{random_id}.{extension}"

    return filename
