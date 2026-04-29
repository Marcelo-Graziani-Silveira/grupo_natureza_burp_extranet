"""
Carregador de dados do Programa de Fidelidade para o banco (PostgreSQL via COPY).

Práticas adotadas:
- Carga idempotente por lote: DELETE por `arquivo_origem` (mesmo .xlsx do download) e COPY
  do CSV tratado, depois alinhar `dt_carga` no lote.
- Tabelas qualificadas com schema (rawdata) para bater com o restante do pipeline.
- Transação por arquivo: commit ao concluir; em falha, rollback e propaga o erro.
- Colunas do relatório de penetração: lista fixa alinhada ao `transform_distrib_penetracao`
  (não reaproveita o cabeçalho do CSV de forma cega).

Como usar:
    python -m bots.extranet_fidelidade.load
    python -m bots.extranet_fidelidade.load --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD
    python -m bots.extranet_fidelidade.load --export distrib_penetracao
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime
from typing import Any, List, Optional, Sequence, Tuple

import psycopg2

from utils.path import get_creds_from_json, setup_download_paths
from utils.logger import setup_logger

from bots.extranet_fidelidade.run_context import (
    add_fidelidade_date_args,
    list_tratado_csv_for_range,
    list_tratado_distrib_penetracao_csv_for_range,
    resolve_date_range_cli,
)

logger = setup_logger(__name__)

# Cupom (resgate) — alinhado ao validador
TABELA_CUPOM_PDV = "rawdata.extranet_gi_boletos_fidelidade"
TABELA_CUPOM_CONSULTOR = "rawdata.extranet_gi_boletos_fidelidade_consultor"
# Penetração desafio GI (DDL rawdata) — ajuste os nomes se o DBA usar outro
TABELA_PENETRACAO_PDV = "rawdata.extranet_gi_fidelidade_distrib_penetracao_pdv"
# Coluna `consultor` no banco deve ser textual (VARCHAR), não int — o GI manda o nome. Ver sql/alter_*.sql
TABELA_PENETRACAO_CONSULTOR = "rawdata.extranet_gi_fidelidade_distrib_penetracao_consultor"

# Ordem = saída do transform_distrib_penetracao (CSV `;` + header)
# Coluna "data" = aaaa-mm-dd (derivada do sufixo dd-mm-aaaa do nome do .xlsx)
COLUNAS_CSV_PENETRACAO_PDV: Tuple[str, ...] = (
    "data",
    "pdv",
    "boletos_desafios_concluido",
    "boletos_fidelidade",
    "penetracao_desafio_fidelidade",
    "arquivo_origem",
    "dt_carga",
)
COLUNAS_CSV_PENETRACAO_CONSULTOR: Tuple[str, ...] = (
    "data",
    "consultor",
    "boletos_desafios_concluido",
    "boletos_fidelidade",
    "penetracao_desafio_fidelidade",
    "arquivo_origem",
    "dt_carga",
)

_EXTRADIRS_CUPOM = ("tratado_consultor", "tratado_pdv")
_EXTRADIRS_PENETRACAO = (
    "tratado_consultor",
    "tratado_pdv",
    "tratado_pdv_distrib_penetracao",
    "tratado_consultor_distrib_penetracao",
)


def _header_csv_para_lista_colunas(file: str) -> str:
    """Primeira linha do CSV (cupom) -> lista de colunas para o COPY, separada por vírgula."""
    with open(file, "r", encoding="utf-8") as f:
        header = f.readline().strip()
    return header.replace(";", ",")


def _carga_um_arquivo(
    cursor: Any,
    file: str,
    tabela: str,
    colunas_copy: str,
    dt_carga: datetime,
) -> None:
    nome_csv = os.path.basename(file)
    nome_xlsx = nome_csv.replace(".csv", ".xlsx")
    copy_sql = f"""
        COPY {tabela} ({colunas_copy})
        FROM stdin WITH CSV HEADER DELIMITER ';'
        """
    cursor.execute(
        f"DELETE FROM {tabela} WHERE arquivo_origem = %s",
        (nome_xlsx,),
    )
    logger.info("    DELETE %s: %s linha(s) removida(s)", nome_xlsx, cursor.rowcount)
    with open(file, "r", encoding="utf-8") as f:
        cursor.copy_expert(sql=copy_sql, file=f)
    cursor.execute(
        f"""
        UPDATE {tabela}
        SET dt_carga = %s
        WHERE arquivo_origem = %s
        """,
        (dt_carga, nome_xlsx),
    )
    logger.info("    dt_carga ajustada em %s linha(s).", cursor.rowcount)


def _carga_lote(
    conn: Any,
    files: List[str],
    tabela: str,
    bloco: str,
    colunas_fixas: Optional[Sequence[str]],
    dt_carga: datetime,
) -> None:
    if not files:
        logger.info("%s: nenhum CSV no intervalo; pulando.", bloco)
        return
    cursor = conn.cursor()
    try:
        for file in files:
            logger.info("  %s: %s", bloco, os.path.basename(file))
            if colunas_fixas is not None:
                colunas_sql = ", ".join(colunas_fixas)
            else:
                colunas_sql = _header_csv_para_lista_colunas(file)
            try:
                _carga_um_arquivo(
                    cursor, file, tabela, colunas_sql, dt_carga
                )
                conn.commit()
            except Exception as e:
                conn.rollback()
                logger.error("Falha na carga de %s: %s", file, e)
                raise
    finally:
        cursor.close()


def _load_cupom(start_date_str: str, end_date_str: str) -> None:
    path = setup_download_paths(
        subdirname="extranet_fidelidade",
        extradirs=list(_EXTRADIRS_CUPOM),
    )
    p_pdv, p_cons = str(path["tratado_pdv"]), str(path["tratado_consultor"])
    files_pdv = list_tratado_csv_for_range(p_pdv, start_date_str, end_date_str)
    files_cons = list_tratado_csv_for_range(
        p_cons, start_date_str, end_date_str
    )
    logger.info(
        "Cupom: intervalo (filtro) %s … %s | PDV: %s arquivo(s) | CONSULTOR: %s arquivo(s)",
        start_date_str,
        end_date_str,
        len(files_pdv),
        len(files_cons),
    )
    logger.info("Pastas: tratado_pdv=%s | tratado_consultor=%s", p_pdv, p_cons)
    if not files_pdv and not files_cons:
        logger.warning(
            "Nenhum CSV de cupom bateu o intervalo. Só entram arquivos cujo NOME seja "
            "fidelidade_DD-MM-AAAA.csv e a data no nome (DD-MM-AAAA) caia nesse "
            "intervalo. Ajuste com --data-inicio e --data-fim (reprocessar datas antigas) "
            "ou rode o transform para o período alvo. Padrão sem args = janela d-3 … d-1 em relação a hoje."
        )
    dt = datetime.now()
    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    conn.autocommit = False
    try:
        _carga_lote(conn, files_pdv, TABELA_CUPOM_PDV, "CUPOM PDV", None, dt)
        _carga_lote(conn, files_cons, TABELA_CUPOM_CONSULTOR, "CUPOM CONSULTOR", None, dt)
    finally:
        conn.close()


def _load_distrib_penetracao(start_date_str: str, end_date_str: str) -> None:
    path = setup_download_paths(
        subdirname="extranet_fidelidade",
        extradirs=list(_EXTRADIRS_PENETRACAO),
    )
    d_pdv = str(path["tratado_pdv_distrib_penetracao"])
    d_cons = str(path["tratado_consultor_distrib_penetracao"])
    files_pdv, files_cons = list_tratado_distrib_penetracao_csv_for_range(
        d_pdv, d_cons, start_date_str, end_date_str
    )
    logger.info(
        "Penetração desafio: intervalo (filtro) %s … %s | PDV: %s arquivo(s) | CONSULTOR: %s arquivo(s)",
        start_date_str,
        end_date_str,
        len(files_pdv),
        len(files_cons),
    )
    logger.info(
        "Pastas: tratado_pdv_distrib_penetracao=%s | tratado_consultor_distrib_penetracao=%s",
        d_pdv,
        d_cons,
    )
    if not files_pdv and not files_cons:
        logger.warning(
            "Nenhum CSV de penetração bateu o intervalo. Padrão de nome: "
            "fidelidade_penetracao_DD-MM-AAAA.csv (e legado com acento). "
            "Ajuste --data-inicio e --data-fim ou use --export cupom se quiser a outra tabela."
        )
    dt = datetime.now()
    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    conn.autocommit = False
    try:
        _carga_lote(
            conn,
            files_pdv,
            TABELA_PENETRACAO_PDV,
            "PENETRACAO PDV",
            COLUNAS_CSV_PENETRACAO_PDV,
            dt,
        )
        _carga_lote(
            conn,
            files_cons,
            TABELA_PENETRACAO_CONSULTOR,
            "PENETRACAO CONSULTOR",
            COLUNAS_CSV_PENETRACAO_CONSULTOR,
            dt,
        )
    finally:
        conn.close()


def load() -> None:
    parser = argparse.ArgumentParser(
        description="Carga extranet_fidelidade (CSV tratado -> banco, COPY).",
    )
    add_fidelidade_date_args(parser)
    parser.add_argument(
        "--export",
        dest="export_type",
        choices=("cupom", "distrib_penetracao"),
        default="cupom",
        help="cupom: boletos resgate. distrib_penetracao: GI distrib. penetração (pastas *_distrib_penetracao).",
    )
    args = parser.parse_args()
    try:
        start_date_str, end_date_str = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    if args.export_type == "cupom":
        _load_cupom(start_date_str, end_date_str)
    else:
        _load_distrib_penetracao(start_date_str, end_date_str)

    logger.info("Carga concluída (export=%s).", args.export_type)


if __name__ == "__main__":
    load()
