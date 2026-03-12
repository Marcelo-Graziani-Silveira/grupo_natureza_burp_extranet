from selenium import webdriver
from _Modulo_natureza import config
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import random
import os

def edge_driver(download_path=config.get_download_path()):
    """Funcao que retorna o edgedriver para o desenvolvimento do RPA selenium

    Args:
        download_path (str, optional): caminho do download para configurar o webdriver. Valor padrao da funcao config.get_download_path().

    Returns:
        WebDriver: webdriver microsoft edge
    """
    # Configurando as opções do navegador
    edge_options = Options()

    ### MATEUS, ATENÇÃO, A LINHA ABAIXO ESTÁ DEPRECADA.
    # O DeepSeek diz o seguinte:
    # This error occurs because the use_chromium attribute doesn't exist in Selenium's Edge Options. Since Microsoft Edge is now Chromium-based by default (since 2020), this setting is no longer needed.
    #edge_options.use_chromium = True

    # Configurações para evitar detecção de automação
    edge_options.add_argument('--disable-blink-features=AutomationControlled')
    edge_options.add_argument('--disable-infobars')
    edge_options.add_argument('--disable-dev-shm-usage')
    edge_options.add_argument('--no-sandbox')
    edge_options.add_argument(f'--window-size={random.randint(800,1200)},{random.randint(600,900)}')
    edge_options.add_argument(f'--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(90,120)}.0.0.0 Edge/{random.randint(90,120)}.0.0.0')

    # Configurações experimentais
    edge_options.add_experimental_option('excludeSwitches', ['enable-automation'])
    edge_options.add_experimental_option('useAutomationExtension', False)
    edge_options.add_experimental_option('prefs', {
        'download.default_directory': download_path,
        'profile.default_content_setting_values.notifications': 2,
        'credentials_enable_service': False,
        'profile.password_manager_enabled': False,
    })

    # Inicializando o Service
    try:
        service = Service(EdgeChromiumDriverManager().install())
    except Exception as e:
        print(f"Erro ao instalar o driver: {e}, tentando usar o driver local")
        # Caminho do driver local padrao dentro de AppData\Local\.edge_fallback se a pasta não existir, cria a pasta e o driver (generalizado para qualquer usuario)
        if not os.path.exists(f"C:\\Users\\{os.getlogin()}\\AppData\\Local\\.edge_fallback"):
            os.makedirs(f"C:\\Users\\{os.getlogin()}\\AppData\\Local\\.edge_fallback")
        service = Service(f"C:\\Users\\{os.getlogin()}\\AppData\\Local\\.edge_fallback\\msedgedriver.exe") 

    # Inicializando o WebDriver
    driver = webdriver.Edge(service=service, options=edge_options)
    
    # Executar JavaScript para ocultar ainda mais a automação
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver
