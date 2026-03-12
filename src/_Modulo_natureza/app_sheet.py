import requests
import os
import json
from .path_utils import credentials_path

# Load the JSON file containing the AppSheet API credentials
root = os.path.dirname(os.path.dirname(__file__))


class App:
    """

    """
    def __init__(self, name: str, appname: str, app_id: str, api_key: str, tables: dict, useremail: str = ""):
        """
        Inicializa uma nova instância da classe App.

        Args:
            name (str): Um nome descritivo para a instância da aplicação.
            appname (str): O nome da aplicação no AppSheet.
            app_id (str): O ID da aplicação AppSheet.
            api_key (str): A chave de acesso da API para a aplicação AppSheet.
            tables (dict): Dicionário mapeando nomes de tabelas às suas chaves primárias.
                           Formato: { "nome_tabela": "chave_primaria_tabela" }
            useremail (str, optional): E-mail do usuário para executar ações como.
                                       Padrão é None.
        """
        self.name = name
        self.appname = appname
        self.useremail = useremail
        self.app_id = app_id
        self.api_key = api_key
        self.tables = tables  # [ { table_name: table_primary_key } ] -> Corrigido para dict no construtor

    def find_all_rows(self, table: str) -> list:
        """
        Lê todas as linhas de uma tabela específica no AppSheet.

        Args:
            table (str): O nome da tabela da qual ler as linhas.
                         Este nome deve existir nas chaves do atributo `self.tables`.

        Returns:
            list: Uma lista de dicionários, onde cada dicionário representa uma linha
                  da tabela em formato JSON. Retorna uma lista vazia se a tabela
                  estiver vazia.

        Raises:
            ValueError: Se o nome da tabela fornecido não for encontrado em `self.tables`.
            requests.exceptions.RequestException: Em caso de erro na requisição HTTP
                                                  (ex: problemas de rede, erro 4xx ou 5xx).
            json.JSONDecodeError: Se a resposta da API não for um JSON válido.
        """
        if table not in self.tables.keys():
            raise ValueError(f"'{table}' não é uma tabela válida. Válidas: {list(self.tables.keys())}")

        if self.useremail:
            body = {
                "Action": "Find",
                "Properties": {
                    "Locale": "pt-BR",
                    "RunAsUserEmail": self.useremail,
                    "Timezone": "America/Sao_Paulo",
                },
                "Rows": [],
            }
        else:
            body = {
                "Action": "Find",
                "Properties": {
                    "Locale": "pt-BR",
                    "Timezone": "America/Sao_Paulo",
                },
                "Rows": [],
            }

        url = f"https://www.appsheet.com/api/v2/apps/{self.app_id}/tables/{table}/Action"

        try:
            response = requests.post(url, headers={
                "Content-Type": "application/json",
                "ApplicationAccessKey": self.api_key,
            }, data=json.dumps(body))
            response.raise_for_status()  # Levanta HTTPError para respostas ruins (4xx ou 5xx)
            json_data = response.json()
            return json_data
        except requests.exceptions.RequestException as error:
            raise
        except json.JSONDecodeError as error:
            raise

    def delete_all_rows(self, ids: list) -> bool:
        """
        Exclui todas as linhas de uma tabela específica no AppSheet.
        Args:
            ids (list): Uma lista de IDs das linhas a serem excluídas.

        Returns:
            bool: True se a exclusão for bem-sucedida (ou se não houver linhas para excluir),
                  False caso contrário.

        Raises:
            requests.exceptions.RequestException: Em caso de erro na requisição HTTP
        """
        try:
            rows_to_delete = ids

            if not rows_to_delete:
                return True

            body = {
                "Action": "Delete",
                "Properties": {
                    "Locale": "pt-BR",
                    "RunAsUserEmail": self.useremail,
                    "Timezone": "America/Sao_Paulo",
                },
                "Rows": [{'atendimentoID': id} for id in rows_to_delete],
            }
            url = f"https://www.appsheet.com/api/v2/apps/{self.app_id}/tables/Atendimentos/Action"

            response = requests.post(url, headers={
                "Content-Type": "application/json",
                "ApplicationAccessKey": self.api_key,
            }, data=json.dumps(body))

            # A API de Delete do AppSheet pode retornar uma resposta vazia em sucesso (status 200)
            # ou uma resposta com JSON (ex: status 200 com detalhes das linhas deletadas).
            # Se houver texto e o status não for de sucesso, raise_for_status() pegará.
            if response.status_code == 200:
                 if response.text:
                    print(f"Resposta da exclusão (JSON): {response.json()}")
                 else:
                    print("Resposta da exclusão vazia, mas com status 200.")
                 print(f"Todas as {len(rows_to_delete)} linhas foram excluídas com sucesso da tabela Atendimentos.")
                 return True
            else:
                response.raise_for_status() # Para outros códigos de erro
                return False # teoricamente não alcançável se raise_for_status funcionar

        except requests.exceptions.RequestException as e:
            # Se a resposta tiver conteúdo, tente logar para depuração
            if hasattr(e, 'response') and e.response is not None and e.response.text:
                print(f"Conteúdo da resposta do erro: {e.response.text}")
            return False
        except json.JSONDecodeError as e: # Pode ocorrer no find_all_rows
            return False
        except KeyError as e:
            return False
        except ValueError as e: # De find_all_rows
            return False


  
