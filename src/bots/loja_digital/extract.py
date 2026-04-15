"""
Extrator de dados da Extranet Loja Digital

Como usar:
    python -m bots.loja_digital.extract [start_date end_date]
    python -m bots.loja_digital.extract --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD
    python -m bots.loja_digital.extract --use-ciclos-db

Exemplos:
    python -m bots.loja_digital.extract # start_date = d-3, end_date = d-1
    python -m bots.loja_digital.extract 2025-08-01 2025-08-31
    python -m bots.loja_digital.extract --data-inicio 2025-08-01 --data-fim 2025-08-31

Parâmetros da requisição API:
    aggregation: pdv
    orderBy: customerReferred
    order: DESC
    leadOrigins: ["ACTIVE"] ou ["RECEPTIVE"]
    calendarType: calendar
    separationType: businessDays
    download: true

Com --use-ciclos-db, o campo years (e alinhamento ao ciclo varejo) usa rawdata.ciclos
via _Modulo_natureza.ciclos_db quando houver ciclo para a data; caso contrário mantém
o ano civil do dia.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta

from _Modulo_natureza import ciclos_db
from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.logger import setup_logger

from bots.loja_digital.run_context import (
    get_default_dates,
    validate_date,
    validate_date_range,
)

logger = setup_logger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Extrator de dados da Loja Digital",
        epilog=(
            "Exemplos:\n"
            "  python -m bots.loja_digital.extract\n"
            "  python -m bots.loja_digital.extract 2025-08-01 2025-08-31\n"
            "  python -m bots.loja_digital.extract --data-inicio 2025-08-01 --data-fim 2025-08-31\n"
            "  python -m bots.loja_digital.extract --use-ciclos-db\n"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "start_date",
        nargs="?",
        help="Data de início no formato YYYY-MM-DD (padrão: 3 dias atrás)",
    )
    parser.add_argument(
        "end_date",
        nargs="?",
        help="Data de fim no formato YYYY-MM-DD (padrão: ontem)",
    )
    parser.add_argument(
        "--data-inicio",
        dest="data_inicio",
        metavar="YYYY-MM-DD",
        help="Alternativa aos argumentos posicionais: início do período",
    )
    parser.add_argument(
        "--data-fim",
        dest="data_fim",
        metavar="YYYY-MM-DD",
        help="Alternativa aos argumentos posicionais: fim do período",
    )
    parser.add_argument(
        "--use-ciclos-db",
        action="store_true",
        help=(
            "Usa rawdata.ciclos (ciclos_db) para o ano/ciclo varejo no parâmetro years "
            "quando existir ciclo para a data do dia; senão mantém o ano civil."
        ),
    )
    return parser.parse_args()


def compute_dates(start_date_str: str, end_date_str: str) -> dict:
    """Metadados do intervalo (ano/mês de referência a partir da data final)."""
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


def _years_param_for_day(current_date: datetime, use_ciclos_db: bool) -> str:
    if not use_ciclos_db:
        return current_date.strftime("%Y")
    row = ciclos_db.get_ciclo_por_data(current_date)
    if not row:
        logger.debug("Sem ciclo no banco para %s — usando ano civil.", current_date.date())
        return current_date.strftime("%Y")
    api = ciclos_db.normalize_ciclo_para_api(row.get("ciclo"))
    if not api or len(api) < 4:
        return current_date.strftime("%Y")
    return api[:4]


def resolve_start_end(args: argparse.Namespace) -> tuple[str, str]:
    """Define intervalo YYYY-MM-DD a partir de CLI."""
    if args.data_inicio and args.data_fim:
        if not validate_date(args.data_inicio):
            logger.error("data_inicio inválida. Use o formato YYYY-MM-DD.")
            sys.exit(1)
        if not validate_date(args.data_fim):
            logger.error("data_fim inválida. Use o formato YYYY-MM-DD.")
            sys.exit(1)
        if not validate_date_range(args.data_inicio, args.data_fim):
            logger.error("data_inicio deve ser anterior ou igual à data_fim.")
            sys.exit(1)
        return args.data_inicio, args.data_fim

    if args.data_inicio or args.data_fim:
        logger.error("Informe --data-inicio e --data-fim juntos.")
        sys.exit(1)

    if args.start_date and args.end_date:
        if not validate_date(args.start_date):
            logger.error("Data de início inválida. Use o formato YYYY-MM-DD.")
            sys.exit(1)
        if not validate_date(args.end_date):
            logger.error("Data de fim inválida. Use o formato YYYY-MM-DD.")
            sys.exit(1)
        if not validate_date_range(args.start_date, args.end_date):
            logger.error("Data de início deve ser anterior ou igual à data de fim.")
            sys.exit(1)
        return args.start_date, args.end_date

    return get_default_dates()


def main():
    args = parse_args()
    start_date_str, end_date_str = resolve_start_end(args)
    use_ciclos_db = bool(args.use_ciclos_db)

    dates = compute_dates(start_date_str, end_date_str)

    logger.info("Iniciando extração de dados: loja_digital")
    if use_ciclos_db:
        logger.info("Modo --use-ciclos-db: years alinhado a rawdata.ciclos quando disponível.")

    endpoints = []

    start_date = datetime.strptime(dates["startCurrentDate"], "%Y-%m-%d")
    end_date = datetime.strptime(dates["endCurrentDate"], "%Y-%m-%d")

    current_date = start_date
    while current_date <= end_date:
        data_str = current_date.strftime("%Y-%m-%d")
        data_formatada = current_date.strftime("%d-%m-%Y")

        data_anterior = current_date - timedelta(days=365)
        data_anterior_str = data_anterior.strftime("%Y-%m-%d")

        years_param = _years_param_for_day(current_date, use_ciclos_db)

        logger.info(f"Configurando endpoints para data: {data_formatada} (years={years_param})")

        for origem in ["ACTIVE", "RECEPTIVE"]:
            logger.info(f"  Configurando endpoint para origem: {origem}")

            nome_arquivo = f"lj_digital_{origem.lower()}_{data_formatada}.xlsx"

            endpoints.append(
                Endpoint(
                    label="extranet_loja_digital",
                    filename=nome_arquivo,
                    route="https://gi-lojadigital.prd.franqueado.grupoboticario.digital/performance-indicators",
                    key="sAO3i5LOxf8qQ4BfPcmf6COSTGSnUIR1k8dpskQ7",
                    params={
                        "aggregation": "pdv",
                        "orderBy": "customerReferred",
                        "order": "DESC",
                        "numPage": "1",
                        "numRows": "7",
                        "years": years_param,
                        "pillars": "Todos",
                        "startCurrentDate": data_str,
                        "endCurrentDate": data_str,
                        "startPreviousDate": data_anterior_str,
                        "endPreviousDate": data_anterior_str,
                        "calendarType": "calendar",
                        "previousPeriodCycleType": "retail-year",
                        "previousPeriodCalendarType": "retail-year",
                        "hour": "00:00+-+23:00",
                        "separationType": "businessDays",
                        "download": "true",
                        "leadOrigins": [origem],
                    },
                )
            )

        current_date += timedelta(days=1)

    logger.info(f"Configurados {len(endpoints)} endpoints para download")

    try:
        download(endpoints)
        logger.info("Download concluído com sucesso")
    except Exception as e:
        logger.error(f"Erro durante o download: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
