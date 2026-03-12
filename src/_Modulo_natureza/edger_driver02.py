from selenium import webdriver
from _Modulo_natureza import config
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import os
import time

def edge_driver02(download_path=config.get_download_path()):
    """Funcao que retorna o edgedriver para o desenvolvimento do RPA selenium
    
    Versão melhorada para resolver problemas com múltiplos downloads
    e evitar travamentos na segunda tela de download.

    Args:
        download_path (str, optional): caminho do download para configurar o webdriver. 
                                       Valor padrao da funcao config.get_download_path().

    Returns:
        WebDriver: webdriver microsoft edge configurado com opções avançadas
    """
    try:
        # Configurando as opções do navegador
        edge_options = Options()

        ### MATEUS, ATENÇÃO, A LINHA ABAIXO ESTÁ DEPRECADA.
        # O DeepSeek diz o seguinte:
        # This error occurs because the use_chromium attribute doesn't exist in Selenium's Edge Options. Since Microsoft Edge is now Chromium-based by default (since 2020), this setting is no longer needed.
        ##edge_options.use_chromium = True  # Garantir compatibilidade com Chromium
        
        # Adicionar argumentos importantes para evitar problemas com downloads
        edge_options.add_argument('--disable-popup-blocking')
        edge_options.add_argument('--safebrowsing-disable-download-protection')
        edge_options.add_argument('--disable-extensions')
        edge_options.add_argument('--disable-gpu')
        edge_options.add_argument('--no-sandbox')
        
        # Configurações avançadas para downloads
        prefs = {
            'download.default_directory': os.path.abspath(download_path),
            'download.prompt_for_download': False,
            'download.directory_upgrade': True,
            'safebrowsing.enabled': True,
            'profile.default_content_settings.popups': 0,
            'download.default_directory_upgrade': True,
            'safebrowsing.disable_download_protection': True,
            'plugins.always_open_pdf_externally': True,  # Abrir PDFs externamente
            'browser.download.manager.showWhenStarting': False,
            'browser.helperApps.neverAsk.saveToDisk': 'application/pdf,application/vnd.ms-excel,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        }
        edge_options.add_experimental_option('prefs', prefs)
        
        # Desabilitar logs de DevTools
        edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])

        # Inicializando o Service
        service = Service(EdgeChromiumDriverManager().install())

        # Inicializando o WebDriver
        driver = webdriver.Edge(service=service, options=edge_options)
        
        # Maximizar janela
        driver.maximize_window()
        
        # Configurar zoom para melhor visualização
        driver.execute_script("document.body.style.zoom='80%'")
        
        # Configurar comportamento de download avançado via CDP
        driver.execute_cdp_cmd('Page.setDownloadBehavior', {
            'behavior': 'allow',
            'downloadPath': os.path.abspath(download_path)
        })
        
        # Configurar timeout para carregamento de página
        driver.set_page_load_timeout(60)
        driver.set_script_timeout(60)
        
        print(f"Navegador configurado com sucesso. Diretório de download: {download_path}")
        
        # Pequena pausa para garantir inicialização completa
        time.sleep(1)
        
        return driver
    except Exception as e:
        print(f"Erro ao configurar navegador Edge: {str(e)}")
        raise 
