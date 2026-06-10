r"""
Backfill historico MAR Reposicao a partir de XLSX locais (planilhas baixadas).

A API so entrega o snapshot do dia; para corrigir arquivos antigos com preco_sell_in
nulo (ex.: relatorio_reposicao20260315.csv) use os XLSX que foram baixados na epoca.

Uso (PYTHONPATH=src):
  # Um arquivo + data do snapshot
  py -m bots.mar_reposicao.backfill_from_xlsx --xlsx D:\dados\reposicao_20260315.xlsx --data-ref 2026-03-15

  # Pasta com XLSX nomeados *YYYYMMDD*.xlsx (data extraida do nome)
  py -m bots.mar_reposicao.backfill_from_xlsx --pasta D:\dados\reposicao_historico

  # Intervalo no load apos gerar CSVs (padrao: mesmo intervalo dos XLSX processados)
  py -m bots.mar_reposicao.backfill_from_xlsx --pasta D:\dados --data-inicio 2026-03-15 --data-fim 2026-04-14 --dry-run
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

from bots.mar_reposicao import transform
from bots.mar_reposicao.inspecionar_preco_sell_in import inspect_xlsx
from bots.mar_reposicao.load import load
from bots.mar_reposicao.run_context import (
    add_date_range_args,
    resolve_data_ref,
    resolve_date_range_cli,
)
from utils.path import setup_download_paths

DATE_IN_NAME_RE = re.compile(r"(\d{8})")


def _date_from_filename(path: Path) -> date | None:
    m = DATE_IN_NAME_RE.search(path.stem)
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%Y%m%d").date()
    except ValueError:
        return None


def _collect_jobs(pasta: Path | None, xlsx: Path | None, data_ref: str | None) -> list[tuple[Path, date]]:
    if xlsx:
        d = resolve_data_ref(data_ref)
        return [(xlsx, d)]
    if not pasta:
        raise ValueError("Informe --xlsx ou --pasta.")
    jobs: list[tuple[Path, date]] = []
    for f in sorted(pasta.rglob("*.xlsx")):
        d = _date_from_filename(f)
        if d is None:
            print(f"[ignorado] sem data no nome: {f}")
            continue
        jobs.append((f, d))
    if not jobs:
        raise FileNotFoundError(f"Nenhum XLSX com YYYYMMDD no nome em {pasta}")
    return jobs


def main() -> int:
    p = argparse.ArgumentParser(description="Backfill MAR Reposicao a partir de XLSX locais.")
    p.add_argument("--xlsx", type=Path, default=None)
    p.add_argument("--pasta", type=Path, default=None)
    p.add_argument("--data-ref", default=None, help="Obrigatorio com --xlsx (YYYY-MM-DD).")
    add_date_range_args(p)
    p.add_argument("--dry-run", action="store_true", help="So inspeciona XLSX, nao grava no banco.")
    p.add_argument("--skip-inspecao", action="store_true")
    args = p.parse_args()

    jobs = _collect_jobs(args.pasta, args.xlsx, args.data_ref)
    paths = setup_download_paths(subdirname="mar_reposicao")
    raw_target = paths["rawdata"] / "relatorio_reposicao.xlsx"

    datas_processadas: list[date] = []
    ok = True

    for xlsx_path, d in jobs:
        print(f"\n--- {xlsx_path.name} -> data-ref {d.isoformat()} ---")
        if not args.skip_inspecao:
            if not inspect_xlsx(xlsx_path):
                print(f"[FALHA] XLSX sem preco preenchido: {xlsx_path}")
                ok = False
                continue

        if args.dry_run:
            datas_processadas.append(d)
            continue

        shutil.copy2(xlsx_path, raw_target)
        transform.transform(xlsx_path=raw_target, data_ref=d)
        datas_processadas.append(d)

    if args.dry_run:
        print(f"\n[dry-run] {len(datas_processadas)} arquivo(s) OK para backfill.")
        return 0 if ok else 1

    if not datas_processadas:
        print("Nenhum arquivo processado.")
        return 1

    intervalo = resolve_date_range_cli(args)
    if intervalo:
        di, df = intervalo
    else:
        di = min(datas_processadas).isoformat()
        df = max(datas_processadas).isoformat()

    print(f"\nCarregando intervalo {di} … {df} …")
    load(data_inicio=di, data_fim=df)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
