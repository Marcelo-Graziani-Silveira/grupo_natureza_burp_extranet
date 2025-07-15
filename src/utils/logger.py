import logging
import sys
import os
from typing import Optional


def _get_log_level() -> int:
    """
    Converte a variável de ambiente LOG_LEVEL para a constante de logging correspondente.

    Retorna:
        int: Nível de logging (padrão: logging.INFO)

    Levanta:
        ValueError: Se o nível especificado for inválido
    """
    level_map = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL
    }

    # Obtém e padroniza o valor da variável de ambiente
    env_level = os.getenv('LOG_LEVEL', 'INFO').upper()

    # Verifica se o nível é válido
    if env_level not in level_map:
        niveis_validos = ', '.join(level_map.keys())
        logging.warning(f'Nível de log inválido: {env_level}. Usando INFO. Níveis válidos: {niveis_validos}')

    return level_map.get(env_level, logging.INFO)


def setup_logger(name: str = "extranet", level: Optional[int] = None) -> logging.Logger:
    """
    Configura e retorna um logger pronto para uso com formatação consistente.

    Configurações:
    - Formato: timestamp - nome - nível - mensagem
    - Saída padrão: stdout
    - Saída opcional: arquivo (quando LOG_FILE está definido)
    - Nível de log: parametrizável ou via variável de ambiente LOG_LEVEL

    Args:
        name (str): Nome do logger (normalmente __name__ do módulo)
        level (Optional[int]): Nível de log específico (sobrescreve LOG_LEVEL)

    Returns:
        logging.Logger: Instância configurada do logger

    Exemplos:
        >>> # Uso básico (herda nível de LOG_LEVEL ou usa INFO)
        >>> logger = setup_logger(__name__)

        >>> # Uso com nível específico
        >>> logger = setup_logger(__name__, logging.DEBUG)

        >>> # Uso com arquivo de log
        >>> os.environ['LOG_FILE'] = 'app.log'
        >>> logger = setup_logger(__name__)
    """
    logger = logging.getLogger(name)

    # Evita handlers duplicados
    if not logger.hasHandlers():
        # Define nível a partir do parâmetro ou variável de ambiente
        logger.setLevel(level if level is not None else _get_log_level())

        # Configura formato padrão
        formatter = logging.Formatter(
            fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # Handler para console (stdout)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # Handler opcional para arquivo
        if log_file := os.getenv("LOG_FILE"):
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

    return logger
