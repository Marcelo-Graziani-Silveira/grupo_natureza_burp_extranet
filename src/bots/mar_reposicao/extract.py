import argparse

from extranet.mar_client import MARClient
from extranet.mar_user import MARUser
from utils.logger import setup_logger
from utils.path import setup_download_paths, get_creds_from_json

logger = setup_logger(__name__)

DEFAULT_FILTER_HISTORIC_PERIOD = "12 Meses"


def _parse_args():
    p = argparse.ArgumentParser(
        description="Extracao MAR Reposicao (relatorio SEM). O periodo e enviado ao MAR em filterHistoricPeriod."
    )
    p.add_argument(
        "--filter-historic-period",
        default=DEFAULT_FILTER_HISTORIC_PERIOD,
        metavar="TEXTO",
        help=(
            'Texto exato do filtro historico na API (ex.: "1 Mes", "2 Meses", "12 Meses"). '
            "Deve coincidir com as opcoes aceitas pelo MAR; padrao: %(default)s"
        ),
    )
    return p.parse_args()


def extract(filter_historic_period: str = DEFAULT_FILTER_HISTORIC_PERIOD):
    """
    Extracao de relatorios MAR REPOSICAO.

    filter_historic_period: valor de filterHistoricPeriod no payload SEM (padrao 12 Meses).
    """
    store_codes = [
        24055, 23259, 910030, 22241, 22455, 13050, 5668, 13045, 22013, 22001, 22012, 21002, 22011,
        17318, 14618, 13401, 35779, 13837, 13841, 35777, 14226, 35780, 900858, 35774, 35775, 35776,
        20040, 20041, 8033, 7731, 8032, 4335, 4336, 4338, 4339, 5959, 7444, 6058, 12425, 12446,
        12529, 12535, 12762, 12763, 12921, 910235, 22242, 23092, 22628, 22015, 22014, 13765, 21825,
        18870, 20022, 21302, 21344,
    ]

    output_dir = setup_download_paths(subdirname="mar_reposicao")["rawdata"]
    periodo = (filter_historic_period or DEFAULT_FILTER_HISTORIC_PERIOD).strip()

    try:
        user_creds = get_creds_from_json(credfile="mar_user_extranet.json")
        user = MARUser(**user_creds)

        logger.info("Inicializando cliente de relatorios MAR")
        client = MARClient(user=user)

        logger.info("Realizando autenticacao...")
        client.authenticate()
        logger.info("Autenticacao bem-sucedida!")

        logger.info("=" * 50)
        logger.info("Relatorio REPOSICAO | filterHistoricPeriod=%s", periodo)
        logger.info("=" * 50)

        reposicao_save_path = output_dir / "relatorio_reposicao.xlsx"

        reposicao_file_path = client.generate_report(
            store_codes=store_codes,
            save_path=reposicao_save_path,
            report_type="REPOSICAO",
            cp_id="10145",
            file_type="XLSX",
            filter_historic_period=periodo,
        )
        logger.info("Relatorio REPOSICAO gerado com sucesso: %s", reposicao_file_path)

    except Exception as e:
        logger.exception("Erro durante execucao: %s", e)
        raise


if __name__ == "__main__":
    args = _parse_args()
    extract(filter_historic_period=args.filter_historic_period)
