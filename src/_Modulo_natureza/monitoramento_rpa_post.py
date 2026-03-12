import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import sys

# Importe sua configuração personalizada (arquivo config.py),
# que contém as credenciais de conexão.
# Ajuste de acordo com seu projeto:
from _Modulo_natureza import config as c

def registrar_execucao(nome_robo, status, detalhes=""):
    """
    Insere um novo registro de execução na tabela monitoramento_rpa,
    armazenando data/hora, status, detalhes e nome do robô.

    :param nome_robo: (str) Nome identificador do robô ou processo.
    :param status: (str) Status da execução (ex: 'Sucesso', 'Falha', etc.).
    :param detalhes: (str) Mensagem complementar com detalhes da execução ou erro.
    """
    # Conexão com o banco de dados
    params = c.get_connection_params()
    conn = None
    try:
        conn = psycopg2.connect(**params)
        cursor = conn.cursor()
        
        # Data/hora do momento da conclusão (ou falha)
        data_hora_atual = datetime.now()

        # Consulta para inserir um novo registro
        sql = """
            INSERT INTO monitoramento_rpa (data_hora, status, detalhes, nome_robo)
            VALUES (%s, %s, %s, %s);
        """
        valores = (data_hora_atual, status, detalhes, nome_robo)

        cursor.execute(sql, valores)
        conn.commit()

        print(f"[MONITORAMENTO] Robô '{nome_robo}' - Status: {status} - Detalhes: {detalhes}")
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Erro ao inserir registro no banco de dados: {str(e)}")
    finally:
        if conn:
            cursor.close()
            conn.close()

def monitorar_rpa(funcao_rpa, nome_robo):
    """
    Executa a função `funcao_rpa` que representa uma das etapas do robô (extract, transform ou load),
    registrando em banco o status (Sucesso/Falha) e detalhes.

    :param funcao_rpa: (function) Função que será executada (ex: extract, transform ou load).
    :param nome_robo: (str) Identificador do RPA (por exemplo, "RPA_Estoque").
    """
    try:
        funcao_rpa()  # Executa o processo (extract/transform/load)
        status = "Sucesso"
        detalhes = f"Etapa '{funcao_rpa.__name__}' executada com sucesso."
        registrar_execucao(nome_robo, status, detalhes)
    except Exception as e:
        status = "Falha"
        detalhes = f"Falha na etapa '{funcao_rpa.__name__}': {str(e)}"
        registrar_execucao(nome_robo, status, detalhes)
        # Caso você queira interromper o script imediatamente ao falhar:
        sys.exit(1)
