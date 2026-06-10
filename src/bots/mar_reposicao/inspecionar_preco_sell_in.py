"""
Inspeciona colunas de preco (Preço tabela / preco_sell_in) no XLSX da API
e no CSV tratado do mar_reposicao.

Uso (PYTHONPATH=src):
  py -m bots.mar_reposicao.inspecionar_preco_sell_in
  py -m bots.mar_reposicao.inspecionar_preco_sell_in --xlsx caminho.xlsx
  py -m bots.mar_reposicao.inspecionar_preco_sell_in --csv caminho.csv
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

from utils.path import setup_download_paths

SHEETS = ("EUDORA", "QUEM_DISSE_BERENICE", "BOTICARIO")
PRECO_ALIASES = (
    "preço tabela",
    "preco tabela",
    "preço sell in",
    "preco sell in",
    "preço sell-in",
    "preco sell-in",
    "preço tabela sell in",
)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).strip().lower())


def _find_preco_col(columns: list[str]) -> str | None:
    normed = {_norm(c): c for c in columns}
    for alias in PRECO_ALIASES:
        if alias in normed:
            return normed[alias]
    for col in columns:
        n = _norm(col)
        if "preco" in n or "preço" in n:
            if "tabela" in n or "sell" in n:
                return col
    return None


def _pct_filled(series: pd.Series) -> tuple[int, int, float]:
    total = len(series)
    if total == 0:
        return 0, 0, 0.0
    filled = int(series.notna().sum())
    non_empty = int(series.astype(str).str.strip().replace({"nan": "", "None": ""}).ne("").sum())
    # numeric non-null
    numeric = pd.to_numeric(series, errors="coerce")
    with_value = int(numeric.notna().sum())
    pct = 100.0 * with_value / total
    return total, with_value, pct


def inspect_xlsx(xlsx_path: Path) -> bool:
    print(f"\n=== XLSX: {xlsx_path} ===")
    ok_all = True
    xl = pd.ExcelFile(xlsx_path)
    print(f"Abas: {xl.sheet_names}")
    for sheet in SHEETS:
        if sheet not in xl.sheet_names:
            print(f"  [{sheet}] AUSENTE")
            ok_all = False
            continue
        df = pd.read_excel(xlsx_path, sheet_name=sheet, nrows=0)
        cols = list(df.columns)
        preco_col = _find_preco_col(cols)
        print(f"  [{sheet}] {len(cols)} colunas")
        preco_like = [c for c in cols if "pre" in _norm(c) and ("tab" in _norm(c) or "sell" in _norm(c))]
        if preco_like:
            print(f"    Colunas preco*: {preco_like}")
        if preco_col:
            df_full = pd.read_excel(xlsx_path, sheet_name=sheet, usecols=[preco_col])
            total, filled, pct = _pct_filled(df_full[preco_col])
            print(f"    Coluna mapeada: {preco_col!r} -> preco_sell_in")
            print(f"    Preenchimento: {filled}/{total} ({pct:.1f}%)")
            if pct < 100:
                ok_all = False
        else:
            print("    [FALHA] Nenhuma coluna de preco encontrada (esperado 'Preço tabela')")
            ok_all = False
    return ok_all


def inspect_csv(csv_path: Path) -> bool:
    print(f"\n=== CSV tratado: {csv_path} ===")
    df = pd.read_csv(csv_path, sep=";", encoding="utf-8", nrows=5)
    print(f"Colunas ({len(df.columns)}): {list(df.columns)}")
    if "preco_sell_in" not in df.columns:
        print("[FALHA] Coluna preco_sell_in ausente no CSV")
        return False
    df_full = pd.read_csv(csv_path, sep=";", encoding="utf-8", usecols=["preco_sell_in", "arquivo_origem"])
    total, filled, pct = _pct_filled(df_full["preco_sell_in"])
    arq = df_full["arquivo_origem"].iloc[0] if len(df_full) else "?"
    print(f"arquivo_origem: {arq}")
    print(f"preco_sell_in: {filled}/{total} ({pct:.1f}%)")
    if pct < 100:
        print("[ALERTA] CSV com nulos em preco_sell_in")
        return False
    print("[OK] CSV com preco_sell_in 100% preenchido")
    return True


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--xlsx", type=Path, default=None)
    p.add_argument("--csv", type=Path, default=None)
    args = p.parse_args()

    paths = setup_download_paths(subdirname="mar_reposicao")
    xlsx = args.xlsx or (paths["rawdata"] / "relatorio_reposicao.xlsx")
    ok = True

    if xlsx.exists():
        ok = inspect_xlsx(xlsx) and ok
    else:
        print(f"XLSX nao encontrado: {xlsx}")
        ok = False

    if args.csv:
        ok = inspect_csv(args.csv) and ok
    else:
        tratado = paths["tratado"]
        csvs = sorted(tratado.glob("relatorio_reposicao*.csv"), key=lambda f: f.stat().st_mtime, reverse=True)
        if csvs:
            ok = inspect_csv(csvs[0]) and ok
        else:
            print(f"\nNenhum CSV em {tratado}")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
