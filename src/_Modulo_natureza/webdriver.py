from selenium import webdriver
from _Modulo_natureza import config
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import os
import undetected_chromedriver as uc    # IMPORTANTE: este pacote undetected_chromedriver não funciona em Python >= 3.12, pois ele importa distutils
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import pandas as pd
import shutil # Importado para deletar o cache, se necessário

#---------------------
# Caminho do cache do webdriver_manager
cache_dir = os.path.expanduser("C:\\Users\\Dados\\.wdm\\drivers\\chromedriver\\win64")  # Windows

# Deletando o cache do webdriver se existir
# if os.path.exists(cache_dir):
#     shutil.rmtree(cache_dir)

def chrome_driver_det(download_path=config.get_download_path(), VD = False):
    """Funcao que retorna o chromedriver para o desenvolvimento do RPA selenium

    Args:
        download_path (str, optional): caminho do download para configurar o webdriver. Valor padrao da funcao config.get_download_path().

    Returns:
        WebDriver: webdriver google chrome
    """
    # Set the download path
    chrome_options = webdriver.ChromeOptions()
    prefs = {'download.default_directory': download_path}
    chrome_options.add_experimental_option('prefs', prefs)

    # Excluindo a flag "enable-automation"
    chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
    if VD == True:
        chrome_options.add_argument("user-data-dir=C:\\Users\\GNA\\AppData\\Local\\Google\\Chrome\\User Data")  # Caminho do diretório do perfil
        chrome_options.add_argument("profile-directory=Profile 1")  # Substitua "Default" pelo nome do perfil, se necessário
        chrome_options.add_argument("--disable-popup-blocking")
        #chrome_options.add_argument("--no-proxy-server")
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

    #-----------Options Google Chrome
    #chrome_options.add_argument("--headless")  # Opcional: Executar em modo headless
    #chrome_options.add_argument("--disable-gpu")  # Necessário para algumas versões do Windows
    #chrome_options.add_argument("--disable-infobars")
    #chrome_options.add_argument("--disable-extensions")

    # Initialize the WebDriver
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=chrome_options)

def chrome_driver(download_path=config.get_download_path()):
    """Funcao que retorna o chromedriver para o desenvolvimento do RPA selenium

    Args:
        download_path (str, optional): caminho do download para configurar o webdriver. Valor padrao da funcao config.get_download_path().

    Returns:
        WebDriver: webdriver google chrome
    """
    try:
        # Configurando as opções do Chrome
        chrome_options= uc.ChromeOptions()
        
        # Definindo preferências de download e desabilitando o serviço de credenciais
        prefs = {'download.default_directory': download_path, 'credentials_enable_service': False}
        chrome_options.add_experimental_option('prefs', prefs)
        
        # Use a opção correta para evitar detecção de automação
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
 
        # Definindo outras opções para o Chrome
        #chrome_options.add_argument("--incognito")
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        #options.add_argument("--headless")  # Opcional: Executar em modo headless
        #options.add_argument("--disable-gpu")  # Necessário para algumas versões do Windows
        #options.add_argument("--disable-infobars")
        #options.add_argument("--disable-extensions")

        # Inicializando o WebDriver usando undetected_chromedriver
        driver = uc.Chrome(options=chrome_options)
        print("Driver inicializado com sucesso!")
        return driver

    except Exception as e:
        print(f"Erro ao iniciar o Chrome WebDriver: {e}")
        raise


    # Excluindo a flag "enable-automation"
    #chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])

    # Initialize the WebDriver
    #service = Service(ChromeDriverManager().install())
    #return webdriver.Chrome(service=service, options=chrome_options)
# Exemplo de uso
#driver = chrome_driver()
#driver.get("https://www.google.com")
#print(driver.title)
#driver.quit()
