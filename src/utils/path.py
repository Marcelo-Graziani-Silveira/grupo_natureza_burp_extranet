import os
import json
from pathlib import Path
from typing import TypedDict, Dict, List
import time
import random
import string


class Creds(TypedDict):
    user: str
    password: str


def get_std_basepath() -> Path:
    base_dir = os.getenv('LOCALAPPDATA', os.path.expanduser('~'))
    os.makedirs(base_dir, exist_ok=True)
    return Path(base_dir)


def get_credentials_path() -> Path:
    """Obtém o caminho onde serão armazenados dadaos baseado no sistema operacional"""
    credpath = os.getenv('CRED_PATH')
    if not credpath:
        credpath = get_std_basepath() / ".rpas_natureza_creds"
    credpath = Path(credpath)
    os.makedirs(credpath, exist_ok=True)
    return credpath


def get_data_path() -> Path:
    """Obtém o caminho das credenciais baseado no sistema operacional"""
    datapath = os.getenv('DATA_PATH')
    if not datapath:
        datapath = get_std_basepath() / ".rpas_natureza_data"
    datapath = Path(datapath)
    os.makedirs(datapath, exist_ok=True)
    return datapath


def get_login_from_json(filename_in_credpath: str) -> Creds:
    """Obtém as credenciais de login do Extranet"""
    creds_file = get_credentials_path() / filename_in_credpath
    if not creds_file.exists():
        raise FileNotFoundError(
            f"Arquivo de credenciais não encontrado: {creds_file}\n"
            "Crie o arquivo com o formato: {\"user\": \"seu_usuario\", \"password\": \"sua_senha\"}"
        )
    with open(creds_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_download_paths(subdirname: str, extradirs: List[str]) -> Dict[str, Path]:
    """Obtém os caminhos de download baseados no sistema operacional"""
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
    Generates a unique filename with:
    - Basename (e.g., "performance_report")
    - Current timestamp (YYYY-MM-DD_HH-MM-SS)
    - Random 6-character ID (e.g., "A3F9K2")
    
    Example output: "performance_report_2025-07-15_14-30-45_A3F9K2.csv"
    """
    # Get current time in structured format
    timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
    
    # Generate a random 6-character ID (letters + digits)
    random_id = ''.join(
        random.choices(string.ascii_uppercase + string.digits, k=6)
    )
    
    # Combine all parts
    filename = f"{basename}_{timestamp}_{random_id}.{extension}"
    
    return filename
