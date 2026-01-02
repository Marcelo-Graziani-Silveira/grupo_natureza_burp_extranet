from utils.path import setup_download_paths
from utils.file_interactions import list_file_today
from utils.path import get_creds_from_json
import psycopg2 
import pandas as pd
import os
from io import StringIO

def load():
    # 1. Configuração e Conexão
    params = get_creds_from_json(credfile='connectioneverest.json')
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()

    path = setup_download_paths(subdirname='mar_reposicao')
    files = list_file_today(path['tratado'])  
    nome_tabela = 'extranet_mar_reposicao'

    if not files:
        print("Nenhum arquivo encontrado.")
        return

    arquivo_path = files[0]
    base_name = os.path.basename(arquivo_path)

    # 2. Limpeza prévia
    query_delete = f"DELETE FROM rawdata.{nome_tabela} WHERE arquivo_origem = '{base_name}'"
    cursor.execute(query_delete)

    # 3. Mapeamento (CSV -> Banco)
    rename_map = {
        'Projeção ciclo + 1': 'projecao_proximo_ciclo',
        'Projeção ciclo + 2': 'projecao_proximo_ciclo_mais_1',
        'Compra inteligente semanal': 'sugestao_compra_semanal',
        'Compra inteligente ciclo + 1': 'compra_inteligente_proximo_ciclo',
        'Compra inteligente ciclo + 2': 'compra_inteligente_proximo_ciclo_mais_1',
    }

    # 4. Definição das Colunas Finais
    colunas_finais = [
        'pdv', 'classe', 'sku', 'descricao', 'categoria', 'subcategoria',
        'data_lancamento', 'data_desativacao', 'dias_sem_venda',
        'projecao_proximo_ciclo', 'projecao_proximo_ciclo_mais_1',
        'promocao_proximo_ciclo', 'promocao_proximo_ciclo_mais_1',
        'estoque_atual', 'estoque_em_transito', 'pedido_pendente',
        'sugestao_compra_semanal', 
        'compra_inteligente_proximo_ciclo', 'compra_inteligente_proximo_ciclo_mais_1',
        'item_desativado', 'data_prevista_regularizacao', 'carteira_bloqueada',
        'planograma', 'quantidade_por_caixa', 'preco_sell_in', 'quantidade',
        'item_analisado', 'arquivo_origem', 'dt_carga', 'marca'
    ]

    # Lista de colunas que SÃO inteiros no banco (bigint)
    # Precisamos garantir que não tenham ".0" no final
    colunas_inteiras = [
        'dias_sem_venda', 'estoque_atual', 'estoque_em_transito', 
        'pedido_pendente', 'sugestao_compra_semanal', 
        'compra_inteligente_proximo_ciclo', 'compra_inteligente_proximo_ciclo_mais_1',
        'quantidade_por_caixa', 'quantidade'
    ]

    try:
        # 5. Carregar e Transformar
        df = pd.read_csv(arquivo_path, sep=';', encoding='utf-8')
        
        # Renomeia
        df.rename(columns=rename_map, inplace=True)

        # Filtra colunas existentes
        colunas_existentes = [c for c in colunas_finais if c in df.columns]
        df_final = df[colunas_existentes].copy() # .copy() evita warnings

        # --- CORREÇÃO DO ERRO "3.0" ---
        # Percorre as colunas que devem ser inteiras e converte
        for col in colunas_inteiras:
            if col in df_final.columns:
                # Converte para numérico forçando erros a virar NaN
                df_final[col] = pd.to_numeric(df_final[col], errors='coerce')
                # Converte para tipo Int64 (Nullable Integer). Isso remove o ".0" e mantém NULLs corretos
                df_final[col] = df_final[col].astype('Int64')

        # 6. Carga via Buffer
        buffer = StringIO()
        # sep=';' e float_format não são necessários para Int64, mas garantem limpeza
        df_final.to_csv(buffer, index=False, header=False, sep=';')
        buffer.seek(0)
        
        colunas_str = ', '.join(df_final.columns)
        
        # Repare que removi o "WITH CSV" e deixei "DELIMITER" e "NULL ''"
        # Isso ajuda a garantir que campos vazios entrem como NULL
        copy_sql = f"COPY rawdata.{nome_tabela} ({colunas_str}) FROM STDIN WITH (FORMAT CSV, DELIMITER ';', NULL '')"
        
        cursor.copy_expert(copy_sql, buffer)
        print(f"Sucesso: {base_name} carregado. ({len(df_final)} linhas)")

    except Exception as e:
        print(f"Erro na carga: {e}")

    finally:
        if not cursor.closed:
            cursor.close()
        if not conn.closed:
            conn.close()


if __name__ == "__main__":
    load()
    