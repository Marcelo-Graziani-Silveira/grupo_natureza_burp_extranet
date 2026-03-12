from selenium import webdriver
from _Modulo_natureza import config
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from webdriver_manager.microsoft import EdgeChromiumDriverManager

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
    #edge_options.use_chromium = True  # Garantir compatibilidade com Chromium

    # Configurar o caminho de download
    edge_options.add_experimental_option('prefs', {'download.default_directory': download_path})

    # Inicializando o Service
    service = Service(EdgeChromiumDriverManager().install())

    # Inicializando o WebDriver
    driver = webdriver.Edge(service=service, options=edge_options)
    return driver
