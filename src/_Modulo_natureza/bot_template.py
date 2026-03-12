import os
import json
from pathlib import Path
import _Modulo_natureza.monitoramento_rpa_post as monitoramento_rpa_post
from _Modulo_natureza.path_utils import data_path

def do_nothing():
    return

class Robo:
    def __init__(self, nome,
                 extract= do_nothing,
                 transform = do_nothing,
                 load = do_nothing):
        self.nome = nome
        self.extract = extract
        self.transform = transform
        self.load = load

    def run_extract(self):
        return monitoramento_rpa_post.monitorar_rpa(self.extract, self.nome)

    def run_transform(self):
        return monitoramento_rpa_post.monitorar_rpa(self.transform, self.nome)

    def run_load(self):
        return monitoramento_rpa_post.monitorar_rpa(self.load, self.nome)

    def setup_paths(self, bot_script_dir: str, bot_specific_extra_paths: dict = {}, data_path_base: Path = data_path):
        """
        Cria ou atualiza o arquivo path.json para um bot específico.

        Esta função cria os diretórios padrão (rawdata, tratado, download)
        dentro de uma estrutura como '{data_path_base}/{bot_name}/'.
        Ela também permite a inclusão de caminhos adicionais e personalizados
        específicos para cada bot.

        Args:
            bot_name (str): O nome do bot (usado para criar subdiretórios em data_path_base).
            bot_specific_extra_paths (dict, optional): Um dicionário contendo definições
                de caminhos extras específicos para o bot. As chaves são os nomes das
                variáveis de caminho e os valores são os caminhos (podem ser absolutos
                ou strings de template usando {bot_script_dir}, {data_path_base}, {bot_name}).
            bot_script_dir (str): O caminho absoluto para o diretório do script principal do bot,
                                  onde o arquivo 'path.json' será salvo.
            data_path_base (str): O caminho base global onde os dados de todos os bots
                                  serão armazenados em seus respectivos subdiretórios.
        """
        bot_name = self.nome
        print(f"--- Configurando paths para o bot: {bot_name} ---")
        print(f"Diretório do script do bot (local do path.json): {bot_script_dir}")
        print(f"Caminho base de dados global (data_path): {data_path_base}")

        # 1. Definir caminhos padrão baseados no data_path_base e bot_name
        standard_paths = {
            "rawdata": os.path.join(data_path_base, bot_name, "rawdata"),
            "tratado": os.path.join(data_path_base, bot_name, "tratado"),
            "download": os.path.join(data_path_base, bot_name, "download")
        }

        # 2. Inicializar a configuração final com os caminhos padrão
        final_paths_config = standard_paths.copy()

        # 3. Processar e mesclar caminhos extras específicos do bot
        #    Os caminhos extras podem sobrescrever os padrão se tiverem a mesma chave.
        for key, path_template in bot_specific_extra_paths.items():
            if isinstance(path_template, str):
                # Substituir placeholders no template do caminho
                # Adicionamos os caminhos padrão como possíveis placeholders também
                path_value = path_template.format(
                    bot_script_dir=bot_script_dir,
                    data_path_base=data_path_base,
                    bot_name=bot_name,
                    standard_rawdata_path=standard_paths["rawdata"],
                    standard_tratado_path=standard_paths["tratado"],
                    standard_download_path=standard_paths["download"]
                )
                # Normalizar o caminho para o formato do SO atual
                final_paths_config[key] = os.path.normpath(path_value)
            else:
                # Se não for uma string, assume-se que é um valor já processado/correto
                final_paths_config[key] = path_template
            print(f"  Path customizado/extra '{key}': {final_paths_config[key]}")


        # 4. Criar todos os diretórios definidos que parecem ser diretórios
        #    (Para evitar tentar criar diretórios para caminhos de arquivos executáveis, etc.)
        print("Garantindo a criação dos diretórios:")
        for key, path_value in final_paths_config.items():
            # Heurística simples: não tenta criar se tiver uma extensão de arquivo comum
            # ou se for um caminho que claramente aponta para um executável.
            # Chaves padrão 'rawdata', 'tratado', 'download' são sempre consideradas diretórios.
            is_standard_dir_key = key in ["rawdata", "tratado", "download"]
            
            # Verifica se o valor é uma string e se parece ser um diretório
            # (não termina com extensões comuns de arquivo ou '.exe')
            looks_like_directory = isinstance(path_value, str) and \
                                   not any(path_value.lower().endswith(ext) for ext in ['.exe', '.csv', '.xlsx', '.xls', '.json', '.txt', '.log', '.zip'])

            if is_standard_dir_key or looks_like_directory:
                try:
                    if not os.path.exists(path_value):
                        os.makedirs(path_value, exist_ok=True)
                        print(f"  Diretório criado para '{key}': {path_value}")
                    else:
                        print(f"  Diretório verificado para '{key}': {path_value}")
                except OSError as e:
                    # Pode falhar se path_value for um arquivo existente, o que é aceitável para algumas chaves.
                    print(f"  Aviso: Não foi possível criar o diretório para '{key}' ({path_value}): {e}. Isso pode ser um caminho de arquivo.")
                except Exception as e:
                    print(f"  Erro inesperado ao tentar criar diretório para '{key}' ({path_value}): {e}")
            else:
                print(f"  '{key}' ({path_value}) não parece ser um diretório padrão ou candidato para criação automática.")


        # 5. Salvar o arquivo path.json no diretório do script do bot
        path_json_filepath = os.path.join(bot_script_dir, "path.json")
        try:
            with open(path_json_filepath, 'w', encoding='utf-8') as f:
                json.dump(final_paths_config, f, indent=4, ensure_ascii=False)
            print(f"'path.json' criado/atualizado em: {path_json_filepath}")
            print("Conteúdo:")
            print(json.dumps(final_paths_config, indent=4, ensure_ascii=False))
        except IOError as e:
            print(f"ERRO ao escrever 'path.json' em {path_json_filepath}: {e}")
            raise
        except Exception as e:
            print(f"ERRO inesperado ao salvar 'path.json': {e}")
            raise
        
        print(f"--- Configuração de paths para {bot_name} concluída ---")
        return # Não é necessário retornar nada
