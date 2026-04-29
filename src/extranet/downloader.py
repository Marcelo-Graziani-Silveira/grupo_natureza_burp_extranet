"""
Rotina de download, que executa a autenticação da Extranet e baixa arquivos dos respectivos endpoints
"""
from typing import List

from extranet.client import ExtranetClient
from extranet.endpoints import Endpoint
from utils.logger import setup_logger
from utils.path import get_creds_from_json, get_credentials_path, setup_download_paths

logger = setup_logger(__name__)


def download(endpoints: List[Endpoint], credfile: str = 'login_extranet.json') -> None:
    """
    Executa o fluxo completo de download de dados do Extranet

    Args:
        endpoints: Lista de endpoints configurados para download
        savepath: Diretório onde os arquivos serão salvos
        credfile: Nome do arquivo de credenciais (padrão: 'login_extranet.json')

    Raises:
        FileNotFoundError: Se o arquivo de credenciais não for encontrado
        Exception: Para outros erros durante a execução
    """
    logger.info("=== Iniciando Download do Extranet ===")
    try:
        logger.info("Obtendo credenciais de %s...", get_credentials_path() / credfile)
        creds = get_creds_from_json(credfile=credfile)
        logger.info(f"Usuário: {creds['user']}")

        logger.info("Autenticando no Extranet...")
        client = ExtranetClient()
        client.authenticate(creds['user'], creds['password'])

        for endpoint in endpoints:
            # Configurar paths - verificar se precisa de rawdata_pessoa ou rawdata_pdv (para extranet_treinamentos)
            if endpoint.label == 'extranet_treinamentos_pessoa':
                rawdata_paths = setup_download_paths(subdirname='extranet_treinamentos', extradirs=['rawdata_pessoa', 'rawdata_pdv'])
                rawdata_path = rawdata_paths.get('rawdata_pessoa', rawdata_paths['rawdata'])
            elif endpoint.label == 'extranet_treinamentos_pdv':
                rawdata_paths = setup_download_paths(subdirname='extranet_treinamentos', extradirs=['rawdata_pessoa', 'rawdata_pdv'])
                rawdata_path = rawdata_paths.get('rawdata_pdv', rawdata_paths['rawdata'])
            elif endpoint.label == "extranet_fidelidade_penetração_desafio":
                # Deve bater com o label do Endpoint em extract (penetração / distribuição).
                # Mesma base que o cupom: .../extranet_fidelidade/; xlsx em rawdata_distrib_penetracao/
                _extra = [
                    "rawdata_distrib_penetracao",
                    "download_distrib_penetracao",
                    "tratado_pdv_distrib_penetracao",
                    "tratado_consultor_distrib_penetracao",
                ]
                rawdata_paths = setup_download_paths(
                    subdirname="extranet_fidelidade",
                    extradirs=_extra,
                )
                rawdata_path = rawdata_paths["rawdata_distrib_penetracao"]
            else:
                rawdata_paths = setup_download_paths(subdirname=endpoint.label)
                rawdata_path = rawdata_paths['rawdata']
            
            logger.info("Processando endpoint %s...", endpoint.label)
            logger.debug("Usando diretório de download: %s", rawdata_path)
            client.download_from_endpoint(endpoint=endpoint, savepath=rawdata_path)

    except FileNotFoundError as e:
        logger.error("Erro de configuração: %s", e)
    except Exception as e:
        logger.exception("Ocorreu um erro durante a execução: %s", e)
