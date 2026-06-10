import argparse
import os
from io import StringIO

import pandas as pd
import psycopg2

from bots.mar_reposicao.run_context import (
    add_date_range_args,
    list_tratado_csv_for_range,
    list_tratado_csv_today,
    resolve_date_range_cli,
)
from utils.path import setup_download_paths, get_creds_from_json

nome_tabela = "extranet_mar_reposicao"

rename_map = {
    "Projeção ciclo + 1": "projecao_proximo_ciclo",
    "Projeção ciclo + 2": "projecao_proximo_ciclo_mais_1",
    "Compra inteligente semanal": "sugestao_compra_semanal",
    "Compra inteligente ciclo + 1": "compra_inteligente_proximo_ciclo",
    "Compra inteligente ciclo + 2": "compra_inteligente_proximo_ciclo_mais_1",
}

colunas_finais = [
    "pdv", "classe", "sku", "descricao", "categoria", "subcategoria",
    "data_lancamento", "data_desativacao", "dias_sem_venda",
    "projecao_proximo_ciclo", "projecao_proximo_ciclo_mais_1",
    "promocao_proximo_ciclo", "promocao_proximo_ciclo_mais_1",
    "estoque_atual", "estoque_em_transito", "pedido_pendente",
    "sugestao_compra_semanal",
    "compra_inteligente_proximo_ciclo", "compra_inteligente_proximo_ciclo_mais_1",
    "item_desativado", "data_prevista_regularizacao", "carteira_bloqueada",
    "planograma", "quantidade_por_caixa", "preco_sell_in", "quantidade",
    "item_analisado", "arquivo_origem", "dt_carga", "marca",
]

colunas_inteiras = [
    "dias_sem_venda", "estoque_atual", "estoque_em_transito",
    "pedido_pendente", "sugestao_compra_semanal",
    "compra_inteligente_proximo_ciclo", "compra_inteligente_proximo_ciclo_mais_1",
    "quantidade_por_caixa", "quantidade",
]


def _load_one(cursor, arquivo_path: str) -> int:
    base_name = os.path.basename(arquivo_path)

    cursor.execute(
        f"DELETE FROM rawdata.{nome_tabela} WHERE arquivo_origem = %s",
        (base_name,),
    )

    df = pd.read_csv(arquivo_path, sep=";", encoding="utf-8")
    df.rename(columns=rename_map, inplace=True)

    colunas_existentes = [c for c in colunas_finais if c in df.columns]
    df_final = df[colunas_existentes].copy()

    for col in colunas_inteiras:
        if col in df_final.columns:
            df_final[col] = pd.to_numeric(df_final[col], errors="coerce")
            df_final[col] = df_final[col].astype("Int64")

    buffer = StringIO()
    df_final.to_csv(buffer, index=False, header=False, sep=";")
    buffer.seek(0)

    colunas_str = ", ".join(df_final.columns)
    copy_sql = (
        f"COPY rawdata.{nome_tabela} ({colunas_str}) "
        "FROM STDIN WITH (FORMAT CSV, DELIMITER ';', NULL '')"
    )
    cursor.copy_expert(copy_sql, buffer)
    nulos_preco = int(df_final["preco_sell_in"].isna().sum()) if "preco_sell_in" in df_final.columns else -1
    print(f"Sucesso: {base_name} carregado ({len(df_final)} linhas, nulos preco_sell_in={nulos_preco})")
    return len(df_final)


def load(data_inicio: str | None = None, data_fim: str | None = None) -> int:
    params = get_creds_from_json(credfile="connectioneverest.json")
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    path = setup_download_paths(subdirname="mar_reposicao")
    if data_inicio and data_fim:
        files = list_tratado_csv_for_range(str(path["tratado"]), data_inicio, data_fim)
        print(f"Intervalo {data_inicio} … {data_fim}: {len(files)} arquivo(s)")
    else:
        files = list_tratado_csv_today(str(path["tratado"]))

    if not files:
        print("Nenhum arquivo encontrado.")
        return 0

    total = 0
    try:
        for arquivo_path in files:
            total += _load_one(cursor, arquivo_path)
    except Exception as e:
        print(f"Erro na carga: {e}")
        raise
    finally:
        if not cursor.closed:
            cursor.close()
        if not conn.closed:
            conn.close()

    print(f"Carga concluida: {len(files)} arquivo(s), {total} linhas.")
    return total


def _parse_args():
    p = argparse.ArgumentParser(description="Load MAR Reposicao CSV -> rawdata.extranet_mar_reposicao")
    add_date_range_args(p)
    return p.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    intervalo = resolve_date_range_cli(args)
    if intervalo:
        load(data_inicio=intervalo[0], data_fim=intervalo[1])
    else:
        load()
