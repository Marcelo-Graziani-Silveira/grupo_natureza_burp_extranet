"""
Configurações para relatórios de Reposição MAR
"""
from typing import List

# Configurações padrão
DEFAULT_CP_ID = "10145"
DEFAULT_USER_ID = "192746"
DEFAULT_CORRELATION_ID = "4be393c9-5639-4869-8c0c-19b16ce976d5"

# Lista de lojas do exemplo (baseada no arquivo reposicao_mar.md)
EXAMPLE_STORE_CODES = [
    23259, 910030, 22241, 22455, 13050, 5668, 13045, 22013, 22001, 22012,
    21002, 22011, 17318, 14618, 13401, 35779, 13837, 13841, 35777, 14226,
    35780, 900858, 35774, 35775, 35776, 20040, 20041, 8033, 7731, 8032,
    4335, 4336, 4338, 4339, 5959, 7444, 6058, 12425, 12446, 12529, 12535,
    12762, 12763, 12921, 910235, 22242, 23092, 22628, 22015, 22014, 13765,
    21825, 18870, 20022, 21302, 21344
]

# Configurações de timeout
DEFAULT_MAX_WAIT_TIME = 300  # 5 minutos
DEFAULT_CHECK_INTERVAL = 10  # 10 segundos

# Configurações de arquivo
DEFAULT_FILE_TYPE = "XLSX"
DEFAULT_HISTORIC_PERIOD = "12 Meses"

# Headers padrão
DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; rv:140.0) Gecko/20100101 Firefox/140.0',
    'Accept': '*/*',
    'Accept-Language': 'en-US',
    'Accept-Encoding': 'gzip, deflate, br',
    'Referer': 'https://extranet.grupoboticario.com.br/',
    'Authorization': 'Basic b2NVc2VySW50ZXJuYWw6Nk5RV0BOU2M1anpEUy1oeg==',
    'Origin': 'https://extranet.grupoboticario.com.br',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'cross-site',
    'Pragma': 'no-cache',
    'Cache-Control': 'no-cache'
}

def get_mar_config() -> dict:
    """
    Retorna configurações padrão para relatórios MAR
    
    Returns:
        dict: Configurações padrão
    """
    return {
        "cp_id": DEFAULT_CP_ID,
        "user_id": DEFAULT_USER_ID,
        "correlation_id": DEFAULT_CORRELATION_ID,
        "max_wait_time": DEFAULT_MAX_WAIT_TIME,
        "check_interval": DEFAULT_CHECK_INTERVAL,
        "file_type": DEFAULT_FILE_TYPE,
        "historic_period": DEFAULT_HISTORIC_PERIOD,
        "headers": DEFAULT_HEADERS.copy(),
        "example_store_codes": EXAMPLE_STORE_CODES.copy()
    }

def get_store_codes_by_region(region: str) -> List[int]:
    """
    Retorna códigos de lojas por região (exemplo)
    
    Args:
        region: Nome da região
        
    Returns:
        List[int]: Lista de códigos de lojas
    """
    # Exemplo de mapeamento por região
    regions = {
        "sul": [23259, 910030, 22241, 22455, 13050],
        "sudeste": [5668, 13045, 22013, 22001, 22012],
        "nordeste": [21002, 22011, 17318, 14618, 13401],
        "norte": [35779, 13837, 13841, 35777, 14226],
        "centro-oeste": [35780, 900858, 35774, 35775, 35776]
    }
    
    return regions.get(region.lower(), EXAMPLE_STORE_CODES)

def validate_store_codes(store_codes: List[int]) -> bool:
    """
    Valida se os códigos de loja são válidos
    
    Args:
        store_codes: Lista de códigos de lojas
        
    Returns:
        bool: True se válido, False caso contrário
    """
    if not store_codes:
        return False
    
    # Verifica se todos são inteiros positivos
    return all(isinstance(code, int) and code > 0 for code in store_codes) 