import argparse
import os
import sys
import warnings

from utils.logger import setup_logger
from utils.path import setup_download_paths

from bots.segmentacao_base.common import read_xlsx_to_output_dataframe
from bots.segmentacao_base.run_context import add_segmentacao_args, expected_rawdata_paths, resolve_ciclos_api_list

warnings.filterwarnings("ignore")

logger = setup_logger("segmentacao_base_transform")


def transform():
    parser = argparse.ArgumentParser(description="Transformação segmentacao_base (rawdata -> tratado)")
    add_segmentacao_args(parser)
    args = parser.parse_args()

    try:
        ciclos = resolve_ciclos_api_list(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    path = setup_download_paths(subdirname="segmentacao_base")
    raw_paths = expected_rawdata_paths(path["rawdata"], ciclos)

    ok = 0
    for xlsx_path in raw_paths:
        if not os.path.isfile(xlsx_path):
            logger.error("Arquivo rawdata ausente: %s", xlsx_path)
            sys.exit(1)

        df = read_xlsx_to_output_dataframe(str(xlsx_path))
        if df is None:
            logger.error("Falha ao ler planilha: %s", xlsx_path)
            sys.exit(1)

        nome_csv = os.path.basename(str(xlsx_path)).replace(".xlsx", ".csv")
        out_path = os.path.join(path["tratado"], nome_csv)
        df.to_csv(out_path, sep=";", encoding="utf-8", index=False)
        logger.info("Gerado: %s (%s linhas)", out_path, len(df))
        ok += 1

    if ok == 0:
        logger.error("Nenhum arquivo processado.")
        sys.exit(1)

    logger.info("Transformação concluída (%s arquivo(s)).", ok)


if __name__ == "__main__":
    transform()
