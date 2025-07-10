import os
from utils.bot_template import Robo
from utils.path import data_path
# Nome do robô
nome_robo = "bot_extranet_loja_digital"
# Cria uma instância do robô
robo = Robo(nome=nome_robo)
extra_paths = { 
    "rawdata_hist": os.path.join(data_path, nome_robo, "rawdata_hist"),
    "tratado_hist": os.path.join(data_path, nome_robo, "tratado_hist")
}
robo.setup_paths(bot_script_dir=os.path.dirname(os.path.abspath(__file__)), bot_specific_extra_paths=extra_paths)
