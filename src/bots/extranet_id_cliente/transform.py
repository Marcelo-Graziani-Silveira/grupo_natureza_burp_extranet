from _Modulo_natureza import config as c 
from _Modulo_natureza import file_interactions as f
from _Modulo_natureza import transform_utils as tu
import pandas as pd
import os
from datetime import datetime
import re
from _Modulo_natureza import monitoramento_rpa_post

def transform():
    base_path = r'C:\Users\GNA\AppData\Local\.rpas_natureza_data\extranet_id_cliente'
    
    path = {
        'rawdata': os.path.join(base_path, 'rawdata'),
        'tratado_pdv': os.path.join(base_path, 'tratado_pdv'),
        'tratado_consultor': os.path.join(base_path, 'tratado_consultor')
    }

    if not os.path.exists(path['tratado_pdv']):
        os.makedirs(path['tratado_pdv'])
    if not os.path.exists(path['tratado_consultor']):
        os.makedirs(path['tratado_consultor'])

    Arquivo_xlsx = f.list_file_today(path['rawdata'])
    
    if not Arquivo_xlsx:
        print(f"AVISO: Nenhum arquivo encontrado hoje na pasta {path['rawdata']}")
        return

    # --- DICIONÁRIO PDV (Mantido conforme última alteração) ---
    dicionario_dtype = {
        'data': 'timestamp',
        'pdv': 'str',
        'atendimentos_id_cliente': 'int64',
        'atendimentos_cpf': 'float64',
        'atendimentos_cpf_totais': 'float64', 
        'atendimentos_indevido': 'float64',    
        'boletos_id': 'int64',
        'total_boletos': 'int64',
        'boletos_indevido': 'int64',
        'arquivo_origem':'str',
        'dt_carga':'timestamp'
    }

    mapeamento = {
        'Unnamed: 0_level_0_PDV': 'pdv',
        'ATENDIMENTOS NO ID CLIENTE_PERÍODO ATUAL': 'atendimentos_id_cliente',
        'ATENDIMENTOS COM CPF (%)_PERÍODO ATUAL': 'atendimentos_cpf',
        'BOLETOS ID_PERÍODO ATUAL': 'boletos_id',
        'TOTAL BOLETOS_PERÍODO ATUAL': 'total_boletos',
        'BOLETOS ID CLIENTE USO INDEVIDO_PERÍODO ATUAL': 'boletos_indevido',
        'ATENDIMENTOS COM CPF (com e sem compra)_PERÍODO ATUAL': 'atendimentos_cpf_totais',
        'ATENDIMENTOS USO INDEVIDO_PERÍODO ATUAL': 'atendimentos_indevido'
    }

    # --- DICIONÁRIO CONSULTOR ATUALIZADO ---
    dicionario_dtype_consultor = {
        'data': 'timestamp',
        'consultor': 'str',
        'atendimentos_id_cliente': 'int64',
        'boletos_id': 'int64',
        'total_boletos': 'int64',
        'boletos_indevido': 'int64',
        'atendimentos_uso_indevido': 'float64', # Nova Coluna D
        'atendimento_com_cpf_iaf': 'float64',    # Nova Coluna E
        'arquivo_origem':'str',
        'dt_carga':'timestamp'
    }

    mapeamento_consultor = {
        'CONSULTOR': 'consultor',
        'ATENDIMENTOS NO ID CLIENTE': 'atendimentos_id_cliente',
        'BOLETOS ID': 'boletos_id',
        'TOTAL BOLETOS': 'total_boletos',
        'BOLETOS ID CLIENTE USO INDEVIDO': 'boletos_indevido',
        'ATENDIMENTOS USO INDEVIDO': 'atendimentos_uso_indevido',        # Coluna D
        '% Atendimentos com CPF (IAF 2026)': 'atendimento_com_cpf_iaf'  # Coluna E
    }

    for file in Arquivo_xlsx:
        print(f"Processando arquivo: {file}")
        try:
            # --- Tratamento ABA PDV ---
            df = pd.read_excel(file, sheet_name='PDV', header=[0,1])
            df_filtros = pd.read_excel(file, sheet_name='FILTROS')
            
            match = re.search(r'\d{2}/\d{2}/\d{4}', str(df_filtros['SELEÇÃO'][1]))
            data_formatada = datetime.strptime(match.group(0), "%d/%m/%Y").strftime("%Y-%m-%d") if match else datetime.today().strftime("%Y-%m-%d")
            
            nome = os.path.basename(file)
            
            df.columns = ['_'.join([str(c1), str(c2)]).strip() for c1, c2 in df.columns]
            df = df.rename(columns={k: v for k, v in mapeamento.items()})
            
            df['data'] = data_formatada
            df['arquivo_origem'] = nome
            df['dt_carga'] = datetime.now()
            
            colunas_finais = [col for col in dicionario_dtype.keys() if col in df.columns]
            df = df[colunas_finais]
            
            df_tratado = tu.normalize_dataframe(df)
            df_tratado = tu.convert_dataframe_types(df_tratado, dicionario_dtype)
            
            caminho_salvar_pdv = os.path.join(path['tratado_pdv'], nome.replace(".xlsx", ".csv"))
            df_tratado.to_csv(caminho_salvar_pdv, sep=';', index=False, encoding='utf-8')
            print(f"Salvo PDV atualizado em: {caminho_salvar_pdv}")

            # --- Tratamento ABA CONSULTOR ATUALIZADO ---
            df_cons = pd.read_excel(file, sheet_name='CONSULTOR')
            
            # Renomeia as colunas conforme mapeamento (incluindo as novas)
            df_cons = df_cons.rename(columns=mapeamento_consultor)
            
            df_cons['data'] = data_formatada
            df_cons['arquivo_origem'] = nome
            df_cons['dt_carga'] = datetime.now()
            
            # Seleciona apenas as colunas definidas no dicionário de tipos
            colunas_cons = [col for col in dicionario_dtype_consultor.keys() if col in df_cons.columns]
            df_cons = df_cons[colunas_cons]
            
            # Normalização e conversão de tipos (IAF 2026 como float64)
            df_cons_tratado = tu.normalize_dataframe(df_cons)
            df_cons_tratado = tu.convert_dataframe_types(df_cons_tratado, dicionario_dtype_consultor)
            
            caminho_salvar_consultor = os.path.join(path['tratado_consultor'], nome.replace(".xlsx", ".csv"))
            df_cons_tratado.to_csv(caminho_salvar_consultor, sep=';', index=False, encoding='utf-8')
            print(f"Salvo Consultor atualizado em: {caminho_salvar_consultor}")
            
        except Exception as e:
            print(f"Erro ao processar arquivo {file}: {e}")

monitoramento_rpa_post.monitorar_rpa(transform, 'bot_id_cliente')