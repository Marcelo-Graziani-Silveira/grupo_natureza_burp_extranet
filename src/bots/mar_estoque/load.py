from utils.path import setup_download_paths
from utils.file_interactions import list_file_today
from utils.path import get_creds_from_json
import psycopg2 
import pandas as pd
import os
from datetime import datetime

def load():
    print("=" * 60)
    print("INICIANDO CARREGAMENTO MAR ESTOQUE")
    print("=" * 60)
    
    #Conectando no banco
    print("\n[1/5] Conectando ao banco de dados...")
    params = get_creds_from_json(credfile='connectioneverest.json')
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    cursor = conn.cursor()
    print("✅ Conectado ao banco de dados")

    # Função para substituir NaT por None em uma linha
    def replace_nat_with_none(row):
        return tuple(None if pd.isna(value) else value for value in row)

    #Setando caminho com os arquivos nao tratados e tratados
    print("\n[2/5] Configurando caminhos...")
    path = setup_download_paths(subdirname='mar_estoque', extradirs=['tratado_completo'])

    #Listando arquivos tratados para serem inseridos no banco
    files = list_file_today(path['tratado'])
    
    if not files:
        print("⚠️  AVISO: Nenhum arquivo encontrado na pasta 'tratado' para processar hoje.")
        print("   Isso significa que não há dados novos para carregar na tabela extranet_mar_estoque.")
        cursor.close()
        conn.close()
        return
    
    print(f"✅ Encontrado(s) {len(files)} arquivo(s) para processar:")
    for f in files:
        print(f"   - {os.path.basename(f)}")

    # Nome da tabela onde os dados serão inseridos
    nome_tabela = 'extranet_mar_estoque'

    # Consulta ao banco para capturar os dados completos dos registros existentes
    print("\n[3/5] Verificando registros existentes no banco...")
    query = f"SELECT * FROM rawdata.{nome_tabela};"
    cursor.execute(query)
    db_data = cursor.fetchall()
    
    # Obter nomes das colunas do banco
    db_columns = [desc[0] for desc in cursor.description]
    db_df = pd.DataFrame(db_data, columns=db_columns)
    
    # Converter sku para numérico para comparação
    if 'sku' in db_df.columns:
        db_df['sku'] = pd.to_numeric(db_df['sku'], errors='coerce')
    
    print(f"✅ Encontrados {len(db_df)} registros já existentes no banco")

    # Carregar o arquivo CSV completo no DataFrame
    csv_file = files[0]  # Primeiro arquivo CSV (ajuste se necessário)
    print(f"\n[4/5] Carregando arquivo: {os.path.basename(csv_file)}")
    csv_df = pd.read_csv(csv_file, sep=';', encoding='utf-8')  # Carregar os dados como string
    print(f"✅ Arquivo carregado com {len(csv_df)} registros")

    # Lista das colunas para inserção no banco
    lista_colunas = csv_df.columns.tolist()

    # Converter 'sku' para numérico
    csv_df['sku'] = pd.to_numeric(csv_df['sku'], errors='coerce')
    
    # Remover linhas com SKU inválido
    csv_df_valid = csv_df[csv_df['sku'].notna()].copy()
    if len(csv_df_valid) < len(csv_df):
        print(f"⚠️  {len(csv_df) - len(csv_df_valid)} registros com SKU inválido foram ignorados")

    # Comparação de dados
    # Identificar SKUs novos (não presentes no banco)
    if not db_df.empty and 'sku' in db_df.columns:
        skus_no_banco = set(db_df['sku'].dropna())
    else:
        skus_no_banco = set()
    
    novos = csv_df_valid[~csv_df_valid['sku'].isin(skus_no_banco)].copy()
    existentes = csv_df_valid[csv_df_valid['sku'].isin(skus_no_banco)].copy()
    
    print(f"\n📊 Análise dos dados:")
    print(f"   - SKUs no arquivo: {len(csv_df_valid)}")
    print(f"   - SKUs novos (não existem no banco): {len(novos)}")
    print(f"   - SKUs existentes (já estão no banco): {len(existentes)}")
    
    # Comparar registros existentes para identificar alterações
    alterados = pd.DataFrame()
    nao_alterados = pd.DataFrame()
    
    if not existentes.empty and not db_df.empty:
        print(f"\n🔍 Verificando se há alterações nos registros existentes...")
        # Fazer merge para comparar
        db_df_comparacao = db_df.set_index('sku')
        existentes_comparacao = existentes.set_index('sku')
        
        # Colunas para comparar (excluir dt_carga da comparação)
        colunas_comparar = [col for col in lista_colunas if col != 'dt_carga' and col in db_df_comparacao.columns]
        
        # Identificar registros que mudaram
        alterados_list = []
        nao_alterados_list = []
        
        for sku in existentes_comparacao.index:
            if sku in db_df_comparacao.index:
                registro_arquivo = existentes_comparacao.loc[sku]
                registro_banco = db_df_comparacao.loc[sku]
                
                # Comparar colunas (ignorar dt_carga)
                mudou = False
                for col in colunas_comparar:
                    if col in registro_arquivo.index and col in registro_banco.index:
                        val_arquivo = registro_arquivo[col]
                        val_banco = registro_banco[col]
                        # Comparar valores (tratando NaN e tipos)
                        if pd.isna(val_arquivo) and pd.isna(val_banco):
                            continue
                        if pd.isna(val_arquivo) or pd.isna(val_banco):
                            mudou = True
                            break
                        # Converter para string para comparação
                        str_arquivo = str(val_arquivo).strip() if val_arquivo is not None else ''
                        str_banco = str(val_banco).strip() if val_banco is not None else ''
                        if str_arquivo != str_banco:
                            mudou = True
                            break
                
                if mudou:
                    alterados_list.append(sku)
                else:
                    nao_alterados_list.append(sku)
        
        if alterados_list:
            alterados = existentes_comparacao.loc[alterados_list].reset_index()
            print(f"   ✅ {len(alterados)} registros existentes tiveram alterações detectadas")
        else:
            print(f"   ℹ️  Nenhuma alteração detectada nos registros existentes")
        
        if nao_alterados_list:
            nao_alterados = existentes_comparacao.loc[nao_alterados_list].reset_index()
            print(f"   ℹ️  {len(nao_alterados)} registros existentes sem alterações (dt_carga original será mantida)")

    # Substituir NaN/NaT por None
    novos = novos.where(pd.notnull(novos), None)
    if not alterados.empty:
        alterados = alterados.where(pd.notnull(alterados), None)

    # Inserir os novos registros no banco
    print("\n[5/5] Processando inserções/atualizações...")
    if not novos.empty:
        # Criar lista de tuplas para inserção
        novos_data = [replace_nat_with_none(row) for row in novos[lista_colunas].to_numpy()]

        cursor.executemany(
            f"""
            INSERT INTO rawdata.{nome_tabela} ({', '.join(lista_colunas)}) 
            VALUES ({', '.join(['%s'] * len(lista_colunas))})
            """,
            novos_data
        )
        print(f"✅ {len(novos_data)} novos registros inseridos na tabela rawdata.{nome_tabela}")
    else:
        print("ℹ️  Nenhum SKU novo encontrado para inserir.")
        print("   Todos os SKUs do arquivo já existem no banco de dados.")
    
    # Atualizar registros que tiveram alterações (incluindo dt_carga)
    if not alterados.empty:
        # Obter dt_carga do arquivo (todos devem ter a mesma)
        if 'dt_carga' in alterados.columns and not alterados['dt_carga'].isna().all():
            dt_carga_atual = alterados['dt_carga'].iloc[0]
        else:
            dt_carga_atual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        print(f"\n🔄 Atualizando {len(alterados)} registros que tiveram alterações...")
        print(f"   Nova dt_carga: {dt_carga_atual}")
        
        try:
            # Criar lista de tuplas para atualização
            alterados_data = [replace_nat_with_none(row) for row in alterados[lista_colunas].to_numpy()]
            
            # Atualizar em lotes usando UPDATE
            batch_size = 1000
            total_updated = 0
            for i in range(0, len(alterados_data), batch_size):
                batch = alterados_data[i:i+batch_size]
                for row in batch:
                    # Construir SET clause dinamicamente
                    set_clauses = []
                    values = []
                    for idx, col in enumerate(lista_colunas):
                        set_clauses.append(f"{col} = %s")
                        values.append(row[idx])
                    values.append(row[lista_colunas.index('sku')])  # Para o WHERE
                    
                    update_query = f"""
                        UPDATE rawdata.{nome_tabela} 
                        SET {', '.join(set_clauses)}
                        WHERE sku = %s
                    """
                    cursor.execute(update_query, values)
                    total_updated += 1
            
            print(f"✅ {total_updated} registros alterados foram atualizados (incluindo dt_carga)")
        except Exception as e:
            print(f"⚠️  AVISO: Erro ao atualizar registros alterados: {e}")
            import traceback
            traceback.print_exc()
    
    if not nao_alterados.empty:
        print(f"\nℹ️  {len(nao_alterados)} registros existentes não tiveram alterações - dt_carga mantida")
    
    # Resumo final da tabela extranet_mar_estoque
    print("\n" + "-" * 60)
    print("📋 RESUMO - Tabela rawdata.extranet_mar_estoque:")
    if not novos.empty:
        print(f"   ✅ {len(novos)} novos registros inseridos (com dt_carga)")
    else:
        print(f"   ℹ️  0 novos registros inseridos")
    
    if not alterados.empty:
        print(f"   ✅ {len(alterados)} registros existentes atualizados (com alterações + dt_carga)")
    else:
        print(f"   ℹ️  0 registros existentes tiveram alterações")
    
    if not nao_alterados.empty:
        print(f"   ℹ️  {len(nao_alterados)} registros existentes sem alterações (dt_carga original mantida)")
    print("-" * 60)
    
    print("\n" + "=" * 60)
    print("PROCESSANDO ARQUIVO COMPLETO (extranet_mar_estoque_completo)")
    print("=" * 60)
    
    files = list_file_today(path['tratado_completo'])
    
    if not files:
        print("⚠️  AVISO: Nenhum arquivo encontrado na pasta 'tratado_completo' para processar hoje.")
        print("   A tabela extranet_mar_estoque_completo não será atualizada.")
        cursor.close()
        conn.close()
        return
    
    print(f"✅ Encontrado(s) {len(files)} arquivo(s) para processar:")
    for f in files:
        print(f"   - {os.path.basename(f)}")

    nome_tabela = 'extranet_mar_estoque_completo' 

    # base name do arquivo
    base_name = os.path.basename(files[0])
    print(f"\n📁 Arquivo origem: {base_name}")

    # Deleta dados da tabela que tem o arquivo_origem igual ao arquivo que está sendo carregado
    print(f"🗑️  Deletando registros antigos com arquivo_origem = '{base_name}'...")
    query_delete = f"DELETE FROM rawdata.{nome_tabela} WHERE arquivo_origem = '{base_name}'"
    cursor.execute(query_delete)
    deleted_count = cursor.rowcount
    print(f"✅ {deleted_count} registros antigos deletados")

    #Lendo header do csv para pegar nome colunas
    print(f"📄 Lendo arquivo e preparando inserção...")
    with open(files[0], 'r', encoding='utf-8') as f:
        header = f.readline().strip()
    
    lista_colunas = header.split(';')
    print(f"✅ {len(lista_colunas)} colunas detectadas no arquivo")

    # Comando SQL COPY para inserir dados do arquivo CSV na tabela
    print(f"📥 Inserindo dados na tabela rawdata.{nome_tabela}...")
    copy_sql = f"""
        COPY rawdata.{nome_tabela} ({', '.join(lista_colunas)})
        FROM stdin WITH CSV HEADER DELIMITER as ';'
        """
    # Executando o comando COPY
    with open(files[0], 'r', encoding='utf-8') as f:
        cursor.copy_expert(sql=copy_sql, file=f)
    
    # Verificar quantos registros foram inseridos
    cursor.execute(f"SELECT COUNT(*) FROM rawdata.{nome_tabela} WHERE arquivo_origem = '{base_name}'")
    count_inseridos = cursor.fetchone()[0]
    print(f"✅ {count_inseridos} registros inseridos na tabela rawdata.{nome_tabela}")
    
    # Resumo final da tabela extranet_mar_estoque_completo
    print("\n" + "-" * 60)
    print("📋 RESUMO - Tabela rawdata.extranet_mar_estoque_completo:")
    print(f"   🗑️  {deleted_count} registros antigos deletados")
    print(f"   ✅ {count_inseridos} registros novos inseridos")
    print("-" * 60)

    # Fechar conexão com o banco
    print("\n🔌 Fechando conexão com banco de dados...")
    cursor.close()
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ CARREGAMENTO FINALIZADO COM SUCESSO")
    print("=" * 60)
    print("\n📊 RESUMO GERAL DO CARREGAMENTO:")
    print(f"   📦 Tabela rawdata.extranet_mar_estoque:")
    if not novos.empty:
        print(f"      • {len(novos)} novos registros inseridos (com dt_carga)")
    else:
        print(f"      • 0 novos registros inseridos")
    if not alterados.empty:
        print(f"      • {len(alterados)} registros existentes atualizados (com alterações + dt_carga)")
    if not nao_alterados.empty:
        print(f"      • {len(nao_alterados)} registros existentes sem alterações (dt_carga original mantida)")
    print(f"   📦 Tabela rawdata.extranet_mar_estoque_completo:")
    print(f"      • {deleted_count} registros antigos deletados")
    print(f"      • {count_inseridos} registros novos inseridos")
    print("=" * 60)

# Monitoramento
if __name__ == "__main__":
    load()
