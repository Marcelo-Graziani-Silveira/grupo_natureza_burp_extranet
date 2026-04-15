"""
Extrator de dados da Extranet Omni Qualidade (E-commerce).

Como usar:
    python -m bots.omni_quality.extract
        # Padrão: 1º dia do mês atual até ontem (d-1)

    python -m bots.omni_quality.extract --data-inicio 2025-08-01 --data-fim 2025-08-31
    python -m bots.omni_quality.extract 2025-08-01 2025-08-31   # legado (posicionais)

Opcional --usar-ciclos-db: expande o intervalo ao span dos ciclos em rawdata.ciclos que interceptam o período.
"""

import argparse
import sys
from datetime import datetime, timedelta

from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.logger import setup_logger

from bots.omni_quality.run_context import add_omni_date_args, resolve_date_range

logger = setup_logger(__name__)


def compute_dates(start_date_str: str, end_date_str: str) -> dict:
    start_current = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_current = datetime.strptime(end_date_str, "%Y-%m-%d")

    start_previous = (start_current - timedelta(days=365)).strftime("%Y-%m-%d")
    end_previous = (end_current - timedelta(days=365)).strftime("%Y-%m-%d")

    return {
        "startCurrentDate": start_date_str,
        "endCurrentDate": end_date_str,
        "startPreviousDate": start_previous,
        "endPreviousDate": end_previous,
        "years": end_current.strftime("%Y"),
        "month": end_current.strftime("%m"),
    }


def parse_args():
    parser = argparse.ArgumentParser(
        description="Extrator de dados do Omni Qualidade E-commerce",
        epilog="Padrão sem datas: 1º do mês atual até ontem (d-1).",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    add_omni_date_args(parser)
    return parser.parse_args()


def main():
    args = parse_args()

    try:
        start_date_str, end_date_str = resolve_date_range(args)
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)

    dates = compute_dates(start_date_str, end_date_str)

    logger.info(
        "Iniciando extração omni_quality: %s a %s (arquivo: omni_qual_%s-%s.xlsx)",
        start_date_str,
        end_date_str,
        dates["month"],
        dates["years"],
    )

    endpoints = [
        Endpoint(
            label="omni_quality",
            filename=f"omni_qual_{dates['month']}-{dates['years']}.xlsx",
            route="https://omnichannel.prd.franqueado.grupoboticario.digital/omni-order-detail",
            key="ESFSTz8adu4OW3rPPjb6E8sML93vSeCi7LGfpFzr",
            params={
                "numPage": "1",
                "numRows": "7",
                "orderBy": "approvalDate",
                "order": "DESC",
                "years": dates["years"],
                "pillars": "Todos",
                "startCurrentDate": dates["startCurrentDate"],
                "endCurrentDate": dates["endCurrentDate"],
                "startPreviousDate": dates["startPreviousDate"],
                "endPreviousDate": dates["endPreviousDate"],
                "calendarType": "calendar",
                "previousPeriodCycleType": "retail-year",
                "previousPeriodCalendarType": "retail-year",
                "hour": "00:00+-+23:00",
                "separationType": "businessDays",
                "download": "true",
            },
            json_get_method=lambda json_obj: json_obj["data"]["downloadUrl"],
        ),
    ]

    try:
        download(endpoints)
    except Exception as e:
        logger.error(f"Erro durante o download: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
