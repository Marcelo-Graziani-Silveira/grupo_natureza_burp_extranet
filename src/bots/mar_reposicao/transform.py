from datetime import date, datetime
import argparse
import os

import pandas as pd

from utils.transform_utils import normalize_dataframe, convert_dataframe_types
from utils.path import setup_download_paths
from bots.mar_reposicao.run_context import add_data_ref_arg, arquivo_origem_for_date, resolve_data_ref

path = setup_download_paths(subdirname="mar_reposicao")

dicionario_dtype = {
    "pdv": "str",
    "classe": "str",
    "sku": "str",
    "descricao": "str",
    "categoria": "str",
    "subcategoria": "str",
    "data_lancamento": "str",
    "data_desativacao": "str",
    "dias_sem_venda": "int64",
    "projecao_proximo_ciclo": "float64",
    "projecao_proximo_ciclo_mais_1": "float64",
    "promocao_proximo_ciclo": "str",
    "promocao_proximo_ciclo_mais_1": "str",
    "estoque_atual": "int64",
    "estoque_em_transito": "int64",
    "pedido_pendente": "int64",
    "sugestao_compra_semanal": "int64",
    "compra_inteligente_proximo_ciclo": "int64",
    "compra_inteligente_proximo_ciclo_mais_1": "int64",
    "item_desativado": "str",
    "data_prevista_regularizacao": "str",
    "carteira_bloqueada": "str",
    "planograma": "str",
    "quantidade_por_caixa": "int64",
    "preco_sell_in": "float64",
    "quantidade": "int64",
    "item_analisado": "str",
    "marca": "str",
    "dt_carga": "timestamp",
    "arquivo_origem": "str",
}

mapeamento = {
    "PDV": "pdv",
    "Classe": "classe",
    "SKU": "sku",
    "Descrição": "descricao",
    "Categoria": "categoria",
    "Subcategoria": "subcategoria",
    "Lançamento": "data_lancamento",
    "Desativação": "data_desativacao",
    "Dias sem venda": "dias_sem_venda",
    "Projeção Próximo Ciclo": "projecao_proximo_ciclo",
    "Projeção Próximo Ciclo + 1": "projecao_proximo_ciclo_mais_1",
    "Promoção Próximo Ciclo": "promocao_proximo_ciclo",
    "Promoção Próximo Ciclo + 1": "promocao_proximo_ciclo_mais_1",
    "Estoque Atual": "estoque_atual",
    "Estoque em Transito": "estoque_em_transito",
    "Pedido Pendente": "pedido_pendente",
    "Compra inteligente semanal/Sugestão de compra": "sugestao_compra_semanal",
    "Compra inteligente Próximo Ciclo": "compra_inteligente_proximo_ciclo",
    "Compra inteligente Próximo Ciclo + 1": "compra_inteligente_proximo_ciclo_mais_1",
    "Item Desativado": "item_desativado",
    "Data Prevista Regularização": "data_prevista_regularizacao",
    "Carteira Bloqueada Para Novos Pedidos": "carteira_bloqueada",
    "Planograma": "planograma",
    "Quantidade por caixa": "quantidade_por_caixa",
    "Preço tabela": "preco_sell_in",
    "Quantidade": "quantidade",
    "Item analisado": "item_analisado",
}


def transform(xlsx_path=None, data_ref: date | None = None) -> str:
    xlsx = xlsx_path or (path["rawdata"] / "relatorio_reposicao.xlsx")
    ref = data_ref or date.today()

    dados_eudora = pd.read_excel(xlsx, sheet_name="EUDORA")
    dados_qdb = pd.read_excel(xlsx, sheet_name="QUEM_DISSE_BERENICE")
    dados_bot = pd.read_excel(xlsx, sheet_name="BOTICARIO")

    dados_eudora["marca"] = "EUD"
    dados_qdb["marca"] = "QDB"
    dados_bot["marca"] = "BOT"

    df = pd.concat([dados_eudora, dados_qdb, dados_bot])
    df = df.drop(columns=[col for col in df.columns if "Histórico" in col])

    df = df.rename(columns={k: v for k, v in mapeamento.items() if k in df.columns})
    df = normalize_dataframe(df)
    df = convert_dataframe_types(df, dicionario_dtype)

    if "preco_sell_in" not in df.columns:
        raise ValueError(
            "Coluna 'Preço tabela' ausente no XLSX — preco_sell_in nao sera gerado. "
            "Verifique o relatorio da API com: py -m bots.mar_reposicao.inspecionar_preco_sell_in"
        )

    df["dt_carga"] = datetime.now()
    nome_arquivo = arquivo_origem_for_date(ref)
    df["arquivo_origem"] = nome_arquivo

    out_path = os.path.join(path["tratado"], nome_arquivo)
    df.to_csv(out_path, index=False, sep=";")
    print(f"CSV gerado: {out_path} ({len(df)} linhas, preco_sell_in preenchido: {df['preco_sell_in'].notna().sum()})")
    return out_path


def _parse_args():
    p = argparse.ArgumentParser(description="Transform MAR Reposicao XLSX -> CSV tratado.")
    add_data_ref_arg(p)
    p.add_argument(
        "--xlsx",
        default=None,
        help="Caminho do XLSX (padrao: rawdata/relatorio_reposicao.xlsx)",
    )
    return p.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    transform(xlsx_path=args.xlsx, data_ref=resolve_data_ref(args.data_ref))
