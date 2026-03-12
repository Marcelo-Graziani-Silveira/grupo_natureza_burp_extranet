import json
import os
from .path_utils import credentials_path

def get_connection_params():
    """Funcao que retorna os parametros de conexao ao banco de dados definido no arquivo 'connection.json'

    Returns:
        dict: dict contendo os parametros de conexao do arquivo 'connection.json'. 
    """
    with open(os.path.join(credentials_path,'connectioneverest.json'), 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)
        return data

## Excluir a existente e descomentar essa ao final da migração ---
#def get_connection_params():
#    """Funcao que retorna os parametros de conexao ao banco de dados definido no arquivo 'connection.json'
#
#    Returns:
#        dict: dict contendo os parametros de conexao do arquivo 'connection.json'. 
#    """
#    with open(os.path.join(credentials_path,'connectioneverest.json'), 'r', encoding='utf-8') as json_file:
#        data = json.load(json_file)
#        return data

def get_connectionagd_params(): #-----Conexão banco agencia de dados
    """Funcao que retorna os parametros de conexao ao banco de dados definido no arquivo 'connection.json'

    Returns:
        dict: dict contendo os parametros de conexao do arquivo 'connection.json'. 
    """
    with open(os.path.join(credentials_path,'connectionagd.json'), 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)
        return data
    
def get_login_mototurbo_params():
    """Funcao que retorna as credenciais de login para a plataforma logistica em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma logistica
    """
    with open(os.path.join(credentials_path,'login_mototurbo.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)

    return login

def get_login_extranet_op_params():
    """Funcao que retorna as credenciais de login de operador para o gera/VD+ em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma gera/vd+
    """
    with open(os.path.join(credentials_path,'login_extranet_op.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)
        
    return login

def get_login_gera_params():
    """Funcao que retorna as credenciais de login para o gera/VD+ em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma gera/vd+
    """
    with open(os.path.join(credentials_path,'login_gera.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)

    return login

def get_login_gera_op_params():
    """Funcao que retorna as credenciais de login para o gera/VD+ em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma gera/vd+
    """
    with open(os.path.join(credentials_path,'login_gera_op.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)

    return login

def get_login_vd_valid_params():
    """Funcao que retorna as credenciais de login para o VD+ em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma vd+
    """
    with open(os.path.join(credentials_path,'login_vd_valid.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)

    return login

def get_login_pratico_boti_params():
    """Funcao que retorna as credenciais de login para o pratico de boti em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma pratico de boti
    """
    with open(os.path.join(credentials_path,'login_pratico_boti.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)

    return login

def get_login_pratico_qdb_params():
    """Funcao que retorna as credenciais de login para o pratico de qdb em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma pratico de qdb
    """
    with open(os.path.join(credentials_path,'login_pratico_qdb.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)

    return login

def get_login_extranet_params():
    """Funcao que retorna as credenciais de login para o gera/VD+ em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma gera/vd+
    """
    with open(os.path.join(credentials_path,'login_extranet.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)
        
    return login

def get_download_path():
    """Funcao que retorna o caminho de download de arquivos definido pelo desenvolvedor no arquivo 'download_path.json'.

    Returns:
        str: caminho para download de arquivos
    """
    with open(os.path.join(credentials_path,'download_path.json'), 'r', encoding='utf-8') as json_file:
        download_path = json.load(json_file)
        return download_path['download_path']
    
def get_file_path(path):
    """Funcao que retorna os caminhos definidos pelo desenvolvedor para encaminhar o arquivos sem tratamento ou arquivos prontos para uso dependendo do caso, 
       os dados tratados e quaisquer outros arquivos utilizados para o desenvolvimento do processo

    Args:
        path (str): caminho do arquivo 'path.json' do projeto

    Returns:
        dict: dict contendo os caminhos configurados para o processo
    """
    with open(path, 'r', encoding='utf-8') as json_file:
        file_path = json.load(json_file)
        return file_path

def raise_exception(text='OCORREU UM ERRO NO PROCESSAMENTO'):
    """Cria uma mensagem de erro generica para processos que foram identificados erros

    Args:
        text (str, optional): texto do erro. Defaults to 'OCORREU UM ERRO NO PROCESSAMENTO'.

    Raises:
        ValueError: erro levantado
    """
    raise ValueError(text)

def create_temporary_table_copy(cursor, nome_tabela):
    """Cria uma tabela temporária no banco copia de uma tabela ja existente, que deixa de existir ao fechar a sessao

    Args:
        cursor (): cursor de conexao do banco
        nome_tabela (_type_): nome da tabela copiada

    Returns:
        str: noma da tabela temporaria criada
    """
    sql_temp = "CREATE TEMP TABLE temp_" + nome_tabela + " (LIKE " + nome_tabela + " INCLUDING ALL);"
    cursor.execute(sql_temp)
    return "temp_" + nome_tabela

def get_login_pl_params():
    """Funcao que retorna as credenciais de login para a plataforma logistica em um dicionario.

    Returns:
        dict: dict contendo o login da plataforma logistica
    """
    with open(os.path.join(credentials_path,'login_pl.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)
        return login

def get_login_linx_cbe_params():
    """Funcao que retorna as credenciais de login para acesso ao sistema linx CBE em um dicionario.

    Returns:
        dict: dict contendo o login do sistema linx CBE
    """
    with open(os.path.join(credentials_path,'login_linx.json'), 'r', encoding='utf-8') as json_file:
        login = json.load(json_file)
        return login

def get_bot_path():
    """Funcao que retorna os caminhos definidos no arquivo path.json do bot que está sendo executado.
    
    Returns:
        dict: dicionário contendo os caminhos configurados para o bot atual
    """
    try:
        # Obtém o caminho do script que está chamando esta função
        import inspect
        caller_frame = inspect.stack()[1]
        caller_file = caller_frame.filename
        bot_dir = os.path.dirname(os.path.abspath(caller_file))
        
        # Constrói o caminho para o path.json do bot
        path_json = os.path.join(bot_dir, 'path.json')
        
        print(f"Procurando path.json em: {path_json}")
        
        if os.path.exists(path_json):
            with open(path_json, 'r', encoding='utf-8') as json_file:
                file_path = json.load(json_file)
                print(f"Caminhos carregados do arquivo: {path_json}")
                return file_path
        else:
            raise FileNotFoundError(f"Arquivo path.json não encontrado em: {bot_dir}")
            
    except Exception as e:
        print(f"Erro ao ler arquivo path.json: {str(e)}")
        return None

def get_appsheet_api_params():
    """Função que retorna os parâmetros da API do AppSheet definidos no arquivo 'app_sheet_api.json'.

    Returns:
        dict: dict contendo os parâmetros da API do AppSheet.
    """
    with open(os.path.join(credentials_path, 'app_sheet_api.json'), 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)
        return data
    
def get_login_exact_spotter_params():
    """Função que retorna os parâmetros da API do AppSheet definidos no arquivo 'app_sheet_api.json'.

    Returns:
        dict: dict contendo os parâmetros da API do AppSheet.
    """
    with open(os.path.join(credentials_path, 'login_exact_spotter.json'), 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)
        return data