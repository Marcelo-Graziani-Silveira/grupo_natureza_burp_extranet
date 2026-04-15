"""
Extrator de dados do Programa de Fidelidade da Extranet

Como usar:
    python -m bots.extranet_fidelidade.extract [start_date end_date]
    python -m bots.extranet_fidelidade.extract --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD
    python -m bots.extranet_fidelidade.extract --use-ciclos-db

Exemplos:
    python -m bots.extranet_fidelidade.extract
        # três dias: d-3, d-2, d-1 (referência padrão = ontem)
    python -m bots.extranet_fidelidade.extract 2025-11-03 2025-11-03
        # legado: mesma janela de 3 dias terminando em 2025-11-03
    python -m bots.extranet_fidelidade.extract --data-inicio 2025-01-01 --data-fim 2025-01-31
        # um arquivo por dia no intervalo (reprocessamento)

Com --use-ciclos-db, o parâmetro years usa rawdata.ciclos (ciclos_db) quando houver ciclo
para a data; caso contrário mantém o ano civil do dia.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta
from typing import List

from _Modulo_natureza import ciclos_db
from extranet.endpoints import Endpoint
from extranet.downloader import download
from utils.logger import setup_logger

from bots.extranet_fidelidade.run_context import (
    get_default_dates,
    validate_date,
    validate_date_range_ordered,
)

logger = setup_logger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Extrator de dados do Programa de Fidelidade",
        epilog=(
            "Veja docstring do módulo para exemplos.\n"
            "  python -m bots.extranet_fidelidade.extract\n"
            "  python -m bots.extranet_fidelidade.extract 2025-11-03 2025-11-03\n"
            "  python -m bots.extranet_fidelidade.extract --data-inicio 2025-01-01 --data-fim 2025-01-05\n"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "start_date",
        nargs="?",
        help="Data de início YYYY-MM-DD (com end_date: ver docstring)",
    )
    parser.add_argument(
        "end_date",
        nargs="?",
        help="Data de fim YYYY-MM-DD",
    )
    parser.add_argument(
        "--data-inicio",
        dest="data_inicio",
        metavar="YYYY-MM-DD",
        help="Intervalo explícito: início (com --data-fim). Um endpoint por dia.",
    )
    parser.add_argument(
        "--data-fim",
        dest="data_fim",
        metavar="YYYY-MM-DD",
        help="Intervalo explícito: fim (com --data-inicio).",
    )
    parser.add_argument(
        "--use-ciclos-db",
        action="store_true",
        help="Usa ciclos_db para o parâmetro years quando existir ciclo para a data.",
    )
    return parser.parse_args()


def _years_param_for_day(day: datetime, use_ciclos_db: bool) -> str:
    if not use_ciclos_db:
        return day.strftime("%Y")
    row = ciclos_db.get_ciclo_por_data(day)
    if not row:
        logger.debug("Sem ciclo no banco para %s — usando ano civil.", day.date())
        return day.strftime("%Y")
    api = ciclos_db.normalize_ciclo_para_api(row.get("ciclo"))
    if not api or len(api) < 4:
        return day.strftime("%Y")
    return api[:4]


def _days_to_extract(args: argparse.Namespace) -> List[datetime]:
    """Lista de datas (meia-noite) para gerar endpoints, uma por dia."""
    if args.data_inicio and args.data_fim:
        if not validate_date(args.data_inicio) or not validate_date(args.data_fim):
            logger.error("Datas inválidas. Use YYYY-MM-DD.")
            sys.exit(1)
        if not validate_date_range_ordered(args.data_inicio, args.data_fim):
            logger.error("data_inicio deve ser <= data_fim.")
            sys.exit(1)
        a = datetime.strptime(args.data_inicio, "%Y-%m-%d")
        b = datetime.strptime(args.data_fim, "%Y-%m-%d")
        out = []
        cur = a
        while cur <= b:
            out.append(cur)
            cur += timedelta(days=1)
        return out

    if args.data_inicio or args.data_fim:
        logger.error("Informe --data-inicio e --data-fim juntos.")
        sys.exit(1)

    if args.start_date and args.end_date:
        if not validate_date(args.start_date) or not validate_date(args.end_date):
            logger.error("Datas inválidas. Use YYYY-MM-DD.")
            sys.exit(1)
        if args.start_date == args.end_date:
            end = datetime.strptime(args.end_date, "%Y-%m-%d")
            return [
                end - timedelta(days=2),
                end - timedelta(days=1),
                end,
            ]
        if not validate_date_range_ordered(args.start_date, args.end_date):
            logger.error("Data de início deve ser <= data de fim.")
            sys.exit(1)
        a = datetime.strptime(args.start_date, "%Y-%m-%d")
        b = datetime.strptime(args.end_date, "%Y-%m-%d")
        out = []
        cur = a
        while cur <= b:
            out.append(cur)
            cur += timedelta(days=1)
        return out

    if args.start_date or args.end_date:
        logger.error("Informe start_date e end_date juntos, ou use o padrão sem argumentos.")
        sys.exit(1)

    di, df = get_default_dates()
    a = datetime.strptime(di, "%Y-%m-%d")
    b = datetime.strptime(df, "%Y-%m-%d")
    out = []
    cur = a
    while cur <= b:
        out.append(cur)
        cur += timedelta(days=1)
    return out


def main():
    args = parse_args()
    use_ciclos_db = bool(args.use_ciclos_db)
    dias = _days_to_extract(args)

    logger.info("Iniciando extração: Programa Fidelidade (%s dia(s))", len(dias))
    if use_ciclos_db:
        logger.info("Modo --use-ciclos-db ativo para o parâmetro years.")

    endpoints = []
    for data_atual in dias:
        data_str = data_atual.strftime("%Y-%m-%d")
        data_formatada = data_atual.strftime("%d-%m-%Y")
        data_anterior = data_atual - timedelta(days=364)
        data_anterior_str = data_anterior.strftime("%Y-%m-%d")

        years_param = _years_param_for_day(data_atual, use_ciclos_db)
        logger.info("Endpoint para %s (years=%s)", data_formatada, years_param)

        nome_arquivo = f"fidelidade_{data_formatada}.xlsx"

        endpoints.append(
            Endpoint(
                label="extranet_fidelidade",
                filename=nome_arquivo,
                route="https://clube-fidelidade.prd.franqueado.grupoboticario.digital/coupon-with-redemption",
                key="bA2nuhyaij52oXw1fgOk31PDIOJymQj99LHJriIw",
                params={
                    "aggregation": "cp",
                    "order": "DESC",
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
                    "transfers": "no-transfers",
                    "download": "true",
                },
            )
        )

    logger.info("Configurados %s endpoints para download", len(endpoints))

    try:
        download(endpoints)
        logger.info("Download concluído com sucesso")
    except Exception as e:
        logger.error("Erro durante o download: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
