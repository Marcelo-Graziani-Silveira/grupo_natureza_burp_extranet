"""
Transformação GI — Distribuição penetração desafio (Programa Fidelidade).

Aba **PDV** (cabeçalho na 1ª linha):
  PDV | Qnt de boleto com desafios concluídos | Qnt de boletos Fidelidade | % Penetração Desafio Fidelidade

Aba **Consultor** (mesma estrutura; 1ª coluna = nomes, VARCHAR no banco).

Atenção: PDV e Consultor são agregações diferentes. Para conferir com o banco, some
**só a coluna** na aba **PDV** e compare com ``SUM(...)`` na tabela ``*_penetracao_pdv``; faça o
mesmo com a aba **Consultor** e ``*_penetracao_consultor``. Não some os totais das duas abas
no Excel: não representa a mesma métrica unificada.

**Convenção (GI penetração):** o extract grava
``fidelidade_penetracao_<dd-mm-aaaa>.xlsx`` (ex.: ``02-01-2026`` = **2 de janeiro** em formato BR, não 1
de fevereiro). A coluna ``data`` no banco/CSV é **AAAA-MM-DD** (ex.: ``2026-01-02``), obtida de
``_data_do_nome_arquivo`` — sem trocar dia e mês.

**Conferir no PostgreSQL (evita desvio vs documento/CSV):**

- Um arquivo: ``WHERE arquivo_origem = 'fidelidade_penetracao_02-01-2026.xlsx'`` (1:1 com a planilha).
- Por intervalo: ``WHERE data::date BETWEEN '2026-01-01' AND '2026-01-02'`` (não use ``BETWEEN``
  só com ``timestamp`` sem cast: o fim vira 02 00:00:00 e corta linhas de 02 com hora > 0, ou
  some vários arquivos no intervalo, não um só).

Lê: rawdata_distrib_penetracao/fidelidade_penetracao_*.xlsx

Requer as abas FILTROS, CP, PDV e CONSULTOR (mesmo critério do cupom). **Arquivo em d-3 (calendário):**
abas incompletas são ignoradas com aviso sem falha de tarefa; demais dias exigem layout completo.
Se **qualquer** arquivo obrigatório falhar, encerra com código 1 no fim.

Grava: tratado_*_distrib_penetracao/*.csv

Como usar:
    python -m bots.extranet_fidelidade.transform_distrib_penetracao
    python -m bots.extranet_fidelidade.transform_distrib_penetracao --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import warnings
from datetime import datetime
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from utils.path import setup_download_paths
from utils.transform_utils import convert_dataframe_types
from utils.logger import setup_logger

from bots.extranet_fidelidade.run_context import (
    add_fidelidade_date_args,
    is_opcional_layout_d3,
    list_rawdata_distrib_penetracao_xlsx_for_range,
    penetracao_xlsx_basename_to_iso,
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


_EXTRA = [
    "rawdata_distrib_penetracao",
    "download_distrib_penetracao",
    "tratado_pdv_distrib_penetracao",
    "tratado_consultor_distrib_penetracao",
]

# Títulos como no xlsx (aba PDV e Consultor)
MAPA_PDV = {
    "PDV": "pdv",
    "Qnt de boleto com desafios concluídos": "boletos_desafios_concluido",
    "Qnt de boletos Fidelidade": "boletos_fidelidade",
    "% Penetração Desafio Fidelidade": "penetracao_desafio_fidelidade",
}

MAPA_CONSULTOR = {
    "Consultor": "consultor",
    "Qnt de boleto com desafios concluídos": "boletos_desafios_concluido",
    "Qnt de boletos Fidelidade": "boletos_fidelidade",
    "% Penetração Desafio Fidelidade": "penetracao_desafio_fidelidade",
}

DT_PDV = {
    "data": "timestamp",
    "pdv": "str",
    "boletos_desafios_concluido": "int64",
    "boletos_fidelidade": "int64",
    "penetracao_desafio_fidelidade": "float64",
    "arquivo_origem": "str",
    "dt_carga": "timestamp",
}

DT_CONS = {
    "data": "timestamp",
    "consultor": "str",
    "boletos_desafios_concluido": "int64",
    "boletos_fidelidade": "int64",
    "penetracao_desafio_fidelidade": "float64",
    "arquivo_origem": "str",
    "dt_carga": "timestamp",
}


# Títulos exatos do cabeçalho — leitura como str evita 1.234 (mil) virar float 1,234
_CSV_INT_COL_TITULOS: Dict[str, type] = {
    "Qnt de boleto com desafios concluídos": str,
    "Qnt de boletos Fidelidade": str,
}


def _parse_int_contagem_brasil(x: Any) -> int:
    """
    Inteiro como no Excel BR: 1.234/1.200.000 = milhares, 12,5 = decimal, vazio = 0.
    Corrige subtotal 183 vs 246 quando o xlsx vira float errado (ex.: 1,234) ou texto milhar.
    """
    if x is None:
        return 0
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        v = float(x)
        if not np.isfinite(v):
            return 0
        return int(round(v))
    t = str(x).strip()
    t = t.replace("\xa0", " ").replace(" ", "")
    if not t or t in ("-", "–", "—") or t.lower() in ("nan", "none"):
        return 0
    if "," in t:
        antes, depois = t.rsplit(",", 1)
        antes = antes.replace(".", "")
        t = f"{antes}.{depois}" if depois else antes
    elif re.match(r"^-?\d{1,3}(?:\.\d{3})+$", t):
        t = t.replace(".", "")
    try:
        v = float(t)
    except ValueError:
        return 0
    if not np.isfinite(v):
        return 0
    return int(round(v))


def _enriquece_qtts(df: pd.DataFrame) -> None:
    for col in ("boletos_desafios_concluido", "boletos_fidelidade"):
        if col in df.columns:
            s = df[col].map(_parse_int_contagem_brasil)
            df[col] = s.astype("Int64")


def _parse_br_percent(x: Any) -> Optional[float]:
    """'69,23%' / '25,00%' -> 69.23 / 25.0 (percentual numérico)."""
    if pd.isna(x) or x is None:
        return None
    s = str(x).strip().replace("\xa0", "")
    if not s or s.lower() in ("nan", "none"):
        return None
    s = s.replace("%", "").replace(" ", "")
    if "," in s and "." in s:
        s = s.replace(".", "")
    s = s.replace(",", ".", 1) if "," in s else s
    try:
        return float(s)
    except ValueError:
        return None


def _read_sheet(path: str, names: List[str]) -> pd.DataFrame:
    x = pd.ExcelFile(path, engine="openpyxl")
    for want in names:
        for sh in x.sheet_names:
            if sh.lower() == want.lower():
                return pd.read_excel(
                    path,
                    sheet_name=sh,
                    header=0,
                    engine="openpyxl",
                    converters={k: str for k in _CSV_INT_COL_TITULOS},
                )
    raise KeyError(f"Aba {names!r} não encontrada. Abas: {x.sheet_names}")


def _rename_and_pct(df: pd.DataFrame, mapa: dict) -> pd.DataFrame:
    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]
    for antigo, novo in mapa.items():
        if antigo in out.columns:
            out = out.rename(columns={antigo: novo})
    if "penetracao_desafio_fidelidade" in out.columns:
        out["penetracao_desafio_fidelidade"] = out["penetracao_desafio_fidelidade"].map(
            _parse_br_percent
        )
    return out


def _data_filtros(path: str, filtros_sheet: str) -> Optional[str]:
    try:
        f = pd.read_excel(path, sheet_name=filtros_sheet, engine="openpyxl")
    except Exception as ex:
        logger.warning("FILTROS: %s", ex)
        return None
    if "SELEÇÃO" in f.columns and len(f["SELEÇÃO"]) > 1:
        s = f["SELEÇÃO"].iloc[1]
    else:
        s = f.to_string()
    m = re.search(r"\d{2}/\d{2}/\d{4}", str(s))
    if m:
        return datetime.strptime(m.group(0), "%d/%m/%Y").strftime("%Y-%m-%d")
    m = re.search(r"\d{2}/\d{2}/\d{4}", f.to_string())
    if m:
        return datetime.strptime(m.group(0), "%d/%m/%Y").strftime("%Y-%m-%d")
    return None


def _data_do_nome_arquivo(nome: str) -> Optional[str]:
    """
    ``fidelidade_penetração_<dd-mm-aaaa>.xlsx`` (sufixo do extract) -> ``'aaaa-mm-dd'`` para a coluna ``data`` no banco.

    Ordem de grupos no nome: (dia, mês, ano) com hífens, como em ``strptime`` ``%d-%m-%Y`` no
    ``extract`` (`data_formatada`). Sobra ISO ``YYYY-MM-DD`` para o PostgreSQL.

    Prioridade sobre FILTROS: alinha carga a filtros ``WHERE data ...`` e ao dia do arquivo.
    """
    m = re.match(
        r"^fidelidade_penetra(?:cao|ção)_(\d{2})-(\d{2})-(\d{4})\.xlsx$",
        nome,
        re.I,
    )
    if not m:
        return None
    dd, mm, yyyy = m.group(1), m.group(2), m.group(3)
    # (dd, mm) do nome = dia-mês; ISO = aaaa-mm-dd
    return f"{yyyy}-{mm}-{dd}"


def _processar_aba(
    path: str,
    sheet_alternatives: List[str],
    mapa: dict,
    dtypes: dict,
    nome: str,
    data: str,
    ts: datetime,
) -> Optional[pd.DataFrame]:
    raw = _read_sheet(path, sheet_alternatives)
    df = _rename_and_pct(raw, mapa)
    _enriquece_qtts(df)
    esperadas = set(mapa.values())
    if not esperadas.issubset(df.columns):
        faltam = esperadas - set(df.columns)
        logger.error(
            "Cabeçalho incompleto na aba %s. Faltam: %s | Colunas lidas: %s",
            sheet_alternatives[0],
            faltam,
            list(df.columns),
        )
        return None
    df["data"] = data
    df["arquivo_origem"] = nome
    df["dt_carga"] = ts
    col_ordem = [c for c in dtypes if c in df.columns]
    df = df[col_ordem]
    df = convert_dataframe_types(df, dtypes)
    if "data" in df.columns:
        # Sempre a partir de `data` (YYYY-MM-DD) já resolvida — nunca re-parse ambíguo
        # (pd.to_datetime com dayfirst em "02-01-2026" virava 1/fev; reforçamos só ISO explicíta abaixo).
        try:
            d_fix = pd.Timestamp(datetime.strptime(data, "%Y-%m-%d"))
        except ValueError:
            logger.error("Parâmetro data inválido (esperado YYYY-MM-DD): %r", data)
            return None
        df["data"] = d_fix
    return df


def transform_distrib_penetracao() -> None:
    parser = argparse.ArgumentParser(
        description="fidelidade_penetracao: xlsx (PDV/Consultor) -> CSV tratado",
    )
    add_fidelidade_date_args(parser)
    args = parser.parse_args()
    try:
        di, df = resolve_date_range_cli(args)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)

    p = setup_download_paths("extranet_fidelidade", extradirs=_EXTRA)
    raw = str(p["rawdata_distrib_penetracao"])
    files = list_rawdata_distrib_penetracao_xlsx_for_range(raw, di, df)
    if not files:
        logger.warning("Nenhum fidelidade_penetracao_*.xlsx (ou legado) em %s", raw)
        return

    erros_arquivo = 0

    for file in files:
        nome = os.path.basename(file)
        file_d_iso = penetracao_xlsx_basename_to_iso(nome)
        logger.info("--- %s", nome)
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
        data = (
            _data_do_nome_arquivo(nome)
            or _data_filtros(file, tabs["filtros"])
            or datetime.now().strftime("%Y-%m-%d")
        )
        logger.info("  Coluna data = %s (prioridade: nome do arquivo > FILTROS > hoje)", data)
        now = datetime.now()

        arquivo_ok = True
        for label, dtip, mapa, tab_key, out_key in (
            (
                "Consultor",
                DT_CONS,
                MAPA_CONSULTOR,
                "consultor",
                "tratado_consultor_distrib_penetracao",
            ),
            ("PDV", DT_PDV, MAPA_PDV, "pdv", "tratado_pdv_distrib_penetracao"),
        ):
            try:
                tdf = _processar_aba(file, [tabs[tab_key]], mapa, dtip, nome, data, now)
                if tdf is None:
                    logger.error(
                        "%s: cabeçalho incompleto ou falha na aba %s (%s)",
                        nome,
                        label,
                        tabs[tab_key],
                    )
                    arquivo_ok = False
                    break
                if "boletos_desafios_concluido" in tdf.columns:
                    soma = tdf["boletos_desafios_concluido"].sum()
                    logger.info(
                        "  %s: %s linhas | soma 'Qnt de boleto com desafios concluídos' (esta aba) = %s",
                        label,
                        len(tdf),
                        int(soma) if pd.notna(soma) else 0,
                    )
                out = os.path.join(
                    p[out_key], nome.replace(".xlsx", ".csv")
                )
                tdf.to_csv(
                    out, sep=";", index=False, encoding="utf-8", date_format="%Y-%m-%d"
                )
                logger.info("  %s: CSV %s", label, out)
            except Exception as e:
                logger.exception("%s — aba %s: %s", nome, label, e)
                arquivo_ok = False
                break
        if not arquivo_ok:
            erros_arquivo += 1

    if erros_arquivo > 0:
        logger.error(
            "Transformação GI distrib./penetração terminou com %s arquivo(s) com falha (de %s no intervalo).",
            erros_arquivo,
            len(files),
        )
        sys.exit(1)

    logger.info("Fim: %s arquivo(s) sem falha.", len(files))


if __name__ == "__main__":
    transform_distrib_penetracao()
