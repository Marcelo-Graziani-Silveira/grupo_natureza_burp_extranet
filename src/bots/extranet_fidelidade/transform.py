"""
Transformador de dados do Programa de Fidelidade da Extranet

Este script realiza a transformação de dados de fidelidade extraídos da extranet.
Os dados são processados em duas abas: CONSULTOR e PDV, gerando CSVs separados.

Requer no xlsx as abas: FILTROS, CP, PDV e CONSULTOR (por arquivo).
**Exceção:** arquivo cujo dia no nome é **d-3 em calendário** (hoje − 3, mesma lógica do extract):
se faltarem CP/PDV/CONSULTOR (ou layout incompleto de abas), o arquivo é ignorado com aviso
**sem** contar falha da tarefa. Se esse dia tiver todas as abas, segue transformação e carga normalmente.
d-2 e d-1 (e qualquer outro dia no intervalo) exigem o layout completo; falha conta para exit 1.
Um arquivo inválido nos dias obrigatórios registra erro; os demais dias do intervalo continuam sendo processados.
Ao final, se houve **qualquer** falha (em dia não opcional ou erro de processamento), encerra com código 1.

Como usar:
    python -m bots.extranet_fidelidade.transform
    python -m bots.extranet_fidelidade.transform --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD
"""

import argparse
import os
import re
import sys
import warnings
from datetime import datetime

import pandas as pd

from utils.path import setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types
from utils.logger import setup_logger

from bots.extranet_fidelidade.run_context import (
    add_fidelidade_date_args,
    cupom_xlsx_basename_to_iso,
    is_opcional_layout_d3,
    list_rawdata_xlsx_for_range,
    resolve_date_range_cli,
)

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)

_REQUIRED_FIDELIDADE_TAB_KEYS = ("filtros", "cp", "pdv", "consultor")


def _normalize_sheet_title(s: object) -> str:
    t = str(s).replace("\xa0", " ").strip()
    t = " ".join(t.split())
    return t.casefold()


def _tabs_normalized_map(path: str, engine: str = "openpyxl") -> dict[str, str]:
    xl = pd.ExcelFile(path, engine=engine)
    m: dict[str, str] = {}
    for sh in xl.sheet_names:
        k = _normalize_sheet_title(sh)
        if k in m:
            raise ValueError(
                f"Duas abas equivalentes após normalizar ({k!r}): {m[k]!r} e {sh!r}"
            )
        m[k] = sh
    return m


def require_fidelidade_standard_tabs(path: str, nome_arquivo: str) -> dict[str, str]:
    """Garante FILTROS, CP, PDV e CONSULTOR. Retorna mapa chave normalizada -> nome original da aba."""
    m = _tabs_normalized_map(path)
    missing = [k for k in _REQUIRED_FIDELIDADE_TAB_KEYS if k not in m]
    if missing:
        raise ValueError(
            f"{nome_arquivo}: faltam abas obrigatórias {missing}. "
            "Esperado: FILTROS, CP, PDV e CONSULTOR (tratamento e carga dependem desse layout). "
            f"Encontradas (normalizadas): {sorted(m.keys())}"
        )
    return m


def extranet_fidelidade_transform():
    parser = argparse.ArgumentParser(
        description="Transformação extranet_fidelidade (rawdata -> tratado_consultor / tratado_pdv)",
    )
    add_fidelidade_date_args(parser)
    args = parser.parse_args()

    try:
        start_date_str, end_date_str = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    logger.info(
        "Iniciando transformação: extranet_fidelidade (%s a %s)",
        start_date_str,
        end_date_str,
    )

    path = setup_download_paths(
        subdirname="extranet_fidelidade",
        extradirs=["tratado_consultor", "tratado_pdv"],
    )

    todos_arquivos = list_rawdata_xlsx_for_range(str(path["rawdata"]), start_date_str, end_date_str)

    if not todos_arquivos:
        logger.warning("Nenhum arquivo xlsx no intervalo em %s", path["rawdata"])
        return

    logger.info("Encontrados %s arquivos para processar", len(todos_arquivos))

    erros_arquivo = 0

    dicionario_dtype_pdv = {
        "data": "timestamp",
        "pdv": "str",
        "boletos_fidelidade_resgate": "int64",
        "boletos_fidelidade": "int64",
        "arquivo_origem": "str",
        "dt_carga": "timestamp",
    }

    mapeamento_pdv = {
        "Unnamed: 0_level_0_CP/PDV/CONSULTOR": "pdv",
        "QTD. DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL": "boletos_fidelidade_resgate",
        "QTD. DE BOLETO FIDELIDADE_PERÍODO ATUAL": "boletos_fidelidade",
    }

    dicionario_dtype_consultor = {
        "data": "timestamp",
        "consultor": "str",
        "boletos_fidelidade_resgate": "int64",
        "boletos_fidelidade": "int64",
        "arquivo_origem": "str",
        "dt_carga": "timestamp",
    }

    mapeamento_consultor = {
        "Unnamed: 0_level_0_CP/PDV/CONSULTOR": "consultor",
        "QTD. DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL": "boletos_fidelidade_resgate",
        "QTD. DE BOLETO FIDELIDADE_PERÍODO ATUAL": "boletos_fidelidade",
        "QTD DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL": "boletos_fidelidade_resgate",
        "QTD DE BOLETO FIDELIDADE_PERÍODO ATUAL": "boletos_fidelidade",
        "EVOLUÇÃO % BOLETO COM RESGATE_Unnamed: 0_level_1": "consultor",
    }

    for file in todos_arquivos:
        nome = os.path.basename(file)
        file_d_iso = cupom_xlsx_basename_to_iso(nome)
        logger.info("Processando arquivo: %s", nome)
        try:
            tabs = require_fidelidade_standard_tabs(file, nome)
        except ValueError as e:
            if is_opcional_layout_d3(file_d_iso) and "faltam abas obrigatórias" in str(e):
                logger.warning(
                    "%s: layout de abas incompleto no d-3 (calendário) — ignorado, sem falha de tarefa: %s",
                    nome,
                    e,
                )
                continue
            logger.error("%s", e)
            erros_arquivo += 1
            continue

        df_filtros = pd.read_excel(file, sheet_name=tabs["filtros"])
        match = re.search(r"\d{2}/\d{2}/\d{4}", str(df_filtros["SELEÇÃO"][1]))

        if not match:
            logger.error("Data não encontrada nos filtros do arquivo: %s", file)
            erros_arquivo += 1
            continue

        primeira_data = match.group(0)
        data_formatada = datetime.strptime(primeira_data, "%d/%m/%Y").strftime("%Y-%m-%d")
        dt_carga = datetime.now()

        try:
            logger.info("  Processando aba CONSULTOR (%s)", tabs["consultor"])
            df = pd.read_excel(
                file,
                sheet_name=tabs["consultor"],
                skiprows=[2],
                header=[0, 1],
            )
            df.columns = ["_".join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
            df = df.rename(columns={k: v for k, v in mapeamento_consultor.items() if v is not None})

            df["data"] = data_formatada
            df["arquivo_origem"] = nome
            df["dt_carga"] = dt_carga

            colunas_existentes = [col for col in dicionario_dtype_consultor.keys() if col in df.columns]
            df = df[colunas_existentes]

            df_tratado = normalize_dataframe(df)
            df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype_consultor)

            csv_name = nome.replace(".xlsx", ".csv")
            caminho_saida = os.path.join(path["tratado_consultor"], csv_name)
            df_tratado.to_csv(caminho_saida, sep=";", index=False, encoding="utf-8")

            logger.info("    CONSULTOR processado com sucesso")

        except Exception as e:
            logger.exception("Erro ao processar aba CONSULTOR em %s: %s", nome, e)
            erros_arquivo += 1
            continue

        try:
            logger.info("  Processando aba PDV (%s)", tabs["pdv"])
            df = pd.read_excel(
                file,
                sheet_name=tabs["pdv"],
                skiprows=[2],
                header=[0, 1],
            )
            df.columns = ["_".join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
            df = df.rename(columns={k: v for k, v in mapeamento_pdv.items() if v is not None})

            df["data"] = data_formatada
            df["arquivo_origem"] = nome
            df["dt_carga"] = dt_carga

            colunas_existentes = [col for col in dicionario_dtype_pdv.keys() if col in df.columns]
            df = df[colunas_existentes]

            df_tratado = normalize_dataframe(df)
            df_tratado = convert_dataframe_types(df_tratado, dicionario_dtype_pdv)

            csv_name = nome.replace(".xlsx", ".csv")
            caminho_saida = os.path.join(path["tratado_pdv"], csv_name)
            df_tratado.to_csv(caminho_saida, sep=";", index=False, encoding="utf-8")

            logger.info("    PDV processado com sucesso")

        except Exception as e:
            logger.exception("Erro ao processar aba PDV em %s: %s", nome, e)
            erros_arquivo += 1
            continue

    if erros_arquivo > 0:
        logger.error(
            "Transformação cupom terminou com %s arquivo(s) com falha (de %s no intervalo). "
            "Verifique downloads incompletos (ex.: xlsx só com FILTROS) ou layout.",
            erros_arquivo,
            len(todos_arquivos),
        )
        sys.exit(1)

    logger.info("Transformação concluída: %s arquivo(s) sem falha.", len(todos_arquivos))


if __name__ == "__main__":
    extranet_fidelidade_transform()
