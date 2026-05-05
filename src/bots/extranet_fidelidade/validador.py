"""
Validação extranet_fidelidade (use `--export` para o modo):

**cupom (padrão):** rawdata/`fidelidade_DD-MM-AAAA.xlsx` (aba PDV) vs
`rawdata.extranet_gi_boletos_fidelidade` — linhas e soma `boletos_fidelidade`.

**distrib_penetracao:** rawdata_distrib_penetracao/`fidelidade_penetracao_*.xlsx` (abas PDV e
Consultor, separadas) vs `extranet_gi_fidelidade_distrib_penetracao_*` — linhas e soma
`boletos_desafios_concluido` por tabela (alinhado ao `transform_distrib_penetracao`).

Intervalo de datas: igual ao extract/load — padrão [d-3, d-1]; `--data-inicio` / `--data-fim`.
Planilha cujo nome é **exatamente o dia calendário d-3** (hoje − 3): sem abas CP/PDV/CONSULTOR a validação
planilha↔banco é **pulada** (alinhado ao transform). Demais dias exigem layout completo.

Exemplos:
    python -m bots.extranet_fidelidade.validador
    python -m bots.extranet_fidelidade.validador --export distrib_penetracao
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import warnings
from datetime import datetime

import pandas as pd
import psycopg2

from utils.logger import setup_logger
from utils.path import get_creds_from_json, setup_download_paths
from utils.transform_utils import normalize_dataframe, convert_dataframe_types

from bots.extranet_fidelidade.transform import require_fidelidade_standard_tabs
from bots.extranet_fidelidade.run_context import (
    add_fidelidade_date_args,
    cupom_xlsx_basename_to_iso,
    is_opcional_layout_d3,
    list_rawdata_distrib_penetracao_xlsx_for_range,
    list_rawdata_xlsx_for_range,
    penetracao_xlsx_basename_to_iso,
    resolve_date_range_cli,
)
from bots.extranet_fidelidade.transform_distrib_penetracao import (
    DT_CONS,
    DT_PDV,
    MAPA_CONSULTOR,
    MAPA_PDV,
    _data_do_nome_arquivo,
    _data_filtros,
    _processar_aba,
)

warnings.filterwarnings("ignore")

logger = setup_logger(__name__)

TABELA_PDV = "rawdata.extranet_gi_boletos_fidelidade"
TABELA_DIST_PDV = "rawdata.extranet_gi_fidelidade_distrib_penetracao_pdv"
TABELA_DIST_CONSULTOR = "rawdata.extranet_gi_fidelidade_distrib_penetracao_consultor"

MAPEAMENTO_PDV = {
    "Unnamed: 0_level_0_CP/PDV/CONSULTOR": "pdv",
    "QTD. DE BOLETO FIDELIDADE COM RESGATE_PERÍODO ATUAL": "boletos_fidelidade_resgate",
    "QTD. DE BOLETO FIDELIDADE_PERÍODO ATUAL": "boletos_fidelidade",
}

DICIONARIO_DTYPE_PDV = {
    "data": "timestamp",
    "pdv": "str",
    "boletos_fidelidade_resgate": "int64",
    "boletos_fidelidade": "int64",
    "arquivo_origem": "str",
    "dt_carga": "timestamp",
}


def metricas_pdv_xlsx(xlsx_path: str, tabs: dict | None = None) -> tuple[int, int]:
    """Mesma lógica da aba PDV em transform (inclui normalize + tipos)."""
    nome = os.path.basename(xlsx_path)

    if tabs is None:
        tabs = require_fidelidade_standard_tabs(xlsx_path, nome)

    df_filtros = pd.read_excel(xlsx_path, sheet_name=tabs["filtros"])
    m = re.search(r"\d{2}/\d{2}/\d{4}", str(df_filtros["SELEÇÃO"][1]))
    if not m:
        raise ValueError("Data não encontrada nos filtros.")
    data_formatada = datetime.strptime(m.group(0), "%d/%m/%Y").strftime("%Y-%m-%d")
    dt_carga = datetime.now()

    df = pd.read_excel(
        xlsx_path,
        sheet_name=tabs["pdv"],
        skiprows=[2],
        header=[0, 1],
    )
    df.columns = ["_".join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
    df = df.rename(columns={k: v for k, v in MAPEAMENTO_PDV.items() if v is not None})
    df["data"] = data_formatada
    df["arquivo_origem"] = nome
    df["dt_carga"] = dt_carga

    colunas_existentes = [col for col in DICIONARIO_DTYPE_PDV.keys() if col in df.columns]
    df = df[colunas_existentes]

    df_tratado = normalize_dataframe(df)
    df_tratado = convert_dataframe_types(df_tratado, DICIONARIO_DTYPE_PDV)

    n = len(df_tratado)
    soma = int(df_tratado["boletos_fidelidade"].sum())
    return n, soma


def metricas_banco(cursor, arquivo_xlsx: str) -> tuple[int, int]:
    cursor.execute(
        f"""
        SELECT
            COUNT(*)::bigint,
            COALESCE(SUM(boletos_fidelidade), 0)::bigint
        FROM {TABELA_PDV}
        WHERE arquivo_origem = %s
        """,
        (arquivo_xlsx,),
    )
    row = cursor.fetchone()
    return int(row[0]), int(row[1])


def metricas_banco_distrib_desafios(cursor, arquivo_xlsx: str, tabela: str) -> tuple[int, int]:
    cursor.execute(
        f"""
        SELECT
            COUNT(*)::bigint,
            COALESCE(SUM(boletos_desafios_concluido), 0)::bigint
        FROM {tabela}
        WHERE arquivo_origem = %s
        """,
        (arquivo_xlsx,),
    )
    row = cursor.fetchone()
    return int(row[0]), int(row[1])


def metricas_distrib_xlsx(xlsx_path: str, tabs: dict | None = None) -> tuple[int, int, int, int]:
    """
    PDV e Consultor: linhas e soma boletos_desafios_concluido (espelha transform_distrib_penetracao).
    """
    nome = os.path.basename(xlsx_path)
    if tabs is None:
        tabs = require_fidelidade_standard_tabs(xlsx_path, nome)
    data = (
        _data_do_nome_arquivo(nome)
        or _data_filtros(xlsx_path, tabs["filtros"])
        or datetime.now().strftime("%Y-%m-%d")
    )
    now = datetime.now()
    tdf_pdv = _processar_aba(xlsx_path, [tabs["pdv"]], MAPA_PDV, DT_PDV, nome, data, now)
    tdf_cons = _processar_aba(
        xlsx_path, [tabs["consultor"]], MAPA_CONSULTOR, DT_CONS, nome, data, now
    )
    if tdf_pdv is None:
        raise ValueError("aba PDV: cabeçalho incompleto ou erro de leitura")
    if tdf_cons is None:
        raise ValueError("aba Consultor: cabeçalho incompleto ou erro de leitura")
    n_pdv = len(tdf_pdv)
    sum_pdv = int(tdf_pdv["boletos_desafios_concluido"].sum())
    n_cons = len(tdf_cons)
    sum_cons = int(tdf_cons["boletos_desafios_concluido"].sum())
    return n_pdv, sum_pdv, n_cons, sum_cons


def _validar_cupom(start_date_str: str, end_date_str: str) -> bool:
    path = setup_download_paths(subdirname="extranet_fidelidade")
    xlsx_paths = list_rawdata_xlsx_for_range(str(path["rawdata"]), start_date_str, end_date_str)

    logger.info(
        "Cupom — validando %s a %s — %s planilha(s) em rawdata (PDV)",
        start_date_str,
        end_date_str,
        len(xlsx_paths),
    )

    if not xlsx_paths:
        logger.error("Nenhuma planilha fidelidade_* no intervalo.")
        return True

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    cursor = conn.cursor()

    failed = False
    try:
        for xlsx_path in xlsx_paths:
            nome = os.path.basename(xlsx_path)
            file_d_iso = cupom_xlsx_basename_to_iso(nome)
            try:
                tabs = require_fidelidade_standard_tabs(xlsx_path, nome)
            except ValueError as e:
                if is_opcional_layout_d3(file_d_iso) and "faltam abas obrigatórias" in str(e):
                    logger.warning(
                        "Cupom %s: d-3 (calendário) sem layout completo — validação ignorada (%s)",
                        nome,
                        e,
                    )
                    continue
                logger.error("Erro ao ler %s: %s", nome, e)
                failed = True
                continue
            try:
                n_xlsx, sum_xlsx = metricas_pdv_xlsx(xlsx_path, tabs=tabs)
            except Exception as e:
                logger.error("Erro ao ler %s: %s", nome, e)
                failed = True
                continue

            n_db, sum_db = metricas_banco(cursor, nome)

            if n_xlsx == n_db and sum_xlsx == sum_db:
                logger.info(
                    "OK %s — linhas=%s soma boletos_fidelidade=%s (planilha e banco).",
                    nome,
                    n_xlsx,
                    sum_xlsx,
                )
            else:
                failed = True
                logger.error(
                    "Falha %s — linhas planilha=%s banco=%s | soma boletos_fidelidade planilha=%s banco=%s",
                    nome,
                    n_xlsx,
                    n_db,
                    sum_xlsx,
                    sum_db,
                )
    finally:
        cursor.close()
        conn.close()

    return failed


def _validar_distrib_penetracao(start_date_str: str, end_date_str: str) -> bool:
    path = setup_download_paths(
        subdirname="extranet_fidelidade",
        extradirs=["rawdata_distrib_penetracao"],
    )
    raw = str(path["rawdata_distrib_penetracao"])
    xlsx_paths = list_rawdata_distrib_penetracao_xlsx_for_range(raw, start_date_str, end_date_str)

    logger.info(
        "Distrib. penetração — validando %s a %s — %s planilha(s) em rawdata_distrib_penetracao",
        start_date_str,
        end_date_str,
        len(xlsx_paths),
    )

    if not xlsx_paths:
        logger.error("Nenhuma planilha fidelidade_penetracao_* no intervalo.")
        return True

    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    cursor = conn.cursor()

    failed = False
    try:
        for xlsx_path in xlsx_paths:
            nome = os.path.basename(xlsx_path)
            file_d_iso = penetracao_xlsx_basename_to_iso(nome)
            try:
                tabs = require_fidelidade_standard_tabs(xlsx_path, nome)
            except ValueError as e:
                if is_opcional_layout_d3(file_d_iso) and "faltam abas obrigatórias" in str(e):
                    logger.warning(
                        "Distrib. %s: d-3 (calendário) sem layout completo — validação ignorada (%s)",
                        nome,
                        e,
                    )
                    continue
                logger.error("Erro ao ler %s: %s", nome, e)
                failed = True
                continue
            try:
                n_pdv_x, s_pdv_x, n_c_x, s_c_x = metricas_distrib_xlsx(xlsx_path, tabs=tabs)
            except Exception as e:
                logger.error("Erro ao ler %s: %s", nome, e)
                failed = True
                continue

            n_pdv_db, s_pdv_db = metricas_banco_distrib_desafios(cursor, nome, TABELA_DIST_PDV)
            n_c_db, s_c_db = metricas_banco_distrib_desafios(
                cursor, nome, TABELA_DIST_CONSULTOR
            )

            ok_pdv = n_pdv_x == n_pdv_db and s_pdv_x == s_pdv_db
            ok_c = n_c_x == n_c_db and s_c_x == s_c_db
            if ok_pdv and ok_c:
                logger.info(
                    "OK %s — PDV: linhas=%s soma desafios=%s | Consultor: linhas=%s soma desafios=%s",
                    nome,
                    n_pdv_x,
                    s_pdv_x,
                    n_c_x,
                    s_c_x,
                )
            else:
                failed = True
                logger.error(
                    "Falha %s — PDV planilha linhas=%s soma=%s | banco linhas=%s soma=%s || "
                    "Consultor planilha linhas=%s soma=%s | banco linhas=%s soma=%s",
                    nome,
                    n_pdv_x,
                    s_pdv_x,
                    n_pdv_db,
                    s_pdv_db,
                    n_c_x,
                    s_c_x,
                    n_c_db,
                    s_c_db,
                )
    finally:
        cursor.close()
        conn.close()

    return failed


def validar():
    parser = argparse.ArgumentParser(
        description=(
            "Validação: planilha vs banco (cupom — boletos_fidelidade; "
            "distrib_penetracao — linhas/soma desafios PDV e Consultor)."
        ),
    )
    add_fidelidade_date_args(parser)
    parser.add_argument(
        "--export",
        dest="export_type",
        choices=("cupom", "distrib_penetracao"),
        default="cupom",
        help="cupom: boletos fidelidade rawdata. distrib_penetracao: GI distrib. penetração.",
    )
    args = parser.parse_args()

    try:
        start_date_str, end_date_str = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    export_type = str(args.export_type)
    if export_type == "cupom":
        failed = _validar_cupom(start_date_str, end_date_str)
    else:
        failed = _validar_distrib_penetracao(start_date_str, end_date_str)

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    validar()
