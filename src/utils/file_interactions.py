import os
import shutil
import time
import datetime as dt
            
def list_file_today(root):
    """Lista os arquivos em um caminho que sofreram alguma alteracao na data atual

    Args:
        root (str): Caminho contendo os arquivos a serem listados

    Returns:
        list: lista de arquivos no caminho que sofreram alteracao na data atual
    """
    out = []
    today = dt.datetime.today().strftime('%d-%m-%Y')
    for path, subdirs, files in os.walk(root):
        for name in files:
            file = os.path.join(path, name)
            if dt.datetime.fromtimestamp(os.path.getmtime(file)).strftime('%d-%m-%Y') == today:
                out.append(file)
    return out

def list_file(root):
    """Lista os arquivos em um caminho

    Args:
        root (str): Caminho contendo os arquivos a serem listados

    Returns:
        list: lista de arquivos no caminho
    """
    out = []
    for path, subdirs, files in os.walk(root):
        for name in files:
            file = os.path.join(path, name)
            out.append(file)
    return out

def get_most_recent_file_today(root):
    """
    Retorna o arquivo mais recentemente modificado no caminho especificado
    que foi alterado na data atual.

    Args:
        root (str): Caminho contendo os arquivos a serem verificados.

    Returns:
        str or None: O caminho completo do arquivo mais recentemente modificado
                     na data atual, ou None se nenhum arquivo for encontrado.
    """
    most_recent_file = None
    most_recent_time = 0  # Usaremos um timestamp para comparação
    today = dt.datetime.today().strftime('%d-%m-%Y')

    for path, _, files in os.walk(root):
        for name in files:
            file_path = os.path.join(path, name)
            file_mod_time = os.path.getmtime(file_path)
            
            # Converte o timestamp de modificação para a data atual para comparação
            if dt.datetime.fromtimestamp(file_mod_time).strftime('%d-%m-%Y') == today:
                if file_mod_time > most_recent_time:
                    most_recent_time = file_mod_time
                    most_recent_file = file_path
                    
    return most_recent_file