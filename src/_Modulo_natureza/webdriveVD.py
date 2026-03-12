from selenium import webdriver
from _Modulo_natureza import config
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
import os
import subprocess
import time
from selenium.webdriver.chrome.options import Options # Se não estiver usando webdriver.ChromeOptions()
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

# Supondo que você tenha um módulo config com get_download_path
# Se não, defina um caminho padrão aqui para teste
class ConfigMock:
    def get_download_path(self):
        return os.path.join(os.path.expanduser("~"), "Downloads", "selenium_downloads_original_profile")

config = ConfigMock() # Substitua pela sua importação real de 'config'

def kill_edge_processes():
    """
    Mata todos os processos do Edge em execução no Windows.
    """
    try:
        # No Windows
        subprocess.run(['taskkill', '/f', '/im', 'msedge.exe'], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL)
        print("Processos do Edge encerrados com sucesso.")
        time.sleep(2)
        return True
    except Exception as e:
        print(f"Erro ao tentar encerrar processos do Edge: {e}")
        return False

def chrome_driver(download_path=None, use_profile=False, profile_name="Profile 2"):
    """
    Funcao que retorna o chromedriver.
    Se use_profile=True, tenta usar o perfil do Chrome especificado diretamente.
    IMPORTANTE: O Chrome DEVE estar fechado (ou pelo menos o perfil especificado não deve
    estar em uso) para que o Selenium possa usar o perfil diretamente.

    Args:
        download_path (str, optional): Caminho do download.
        use_profile (bool, optional): Se True, usa o perfil especificado. Defaults to False.
        profile_name (str, optional): Nome da pasta do perfil (ex: "Profile 2", "Default").

    Returns:
        WebDriver: Instância do webdriver google chrome.
                   Retorna None se use_profile=True e ocorrer um erro ao iniciar com o perfil.
    """
    if download_path is None:
        download_path = config.get_download_path()

    chrome_options = Options()
    prefs = {
        'download.default_directory': download_path,
        'download.prompt_for_download': False,
        'directory_upgrade': True
    }
    chrome_options.add_experimental_option('prefs', prefs)
    chrome_options.add_experimental_option('excludeSwitches', ['enable-automation', 'enable-logging'])
    chrome_options.add_argument("--log-level=3")

    if use_profile:
        user_data_dir_path = r"C:\Users\GNA\AppData\Local\Google\Chrome\User Data"
        print(f"Tentando usar o perfil: User Data Dir='{user_data_dir_path}', Profile='{profile_name}'")
        print("CERTIFIQUE-SE DE QUE NENHUMA INSTÂNCIA DO CHROME ESTEJA USANDO ESTE PERFIL!")
        chrome_options.add_argument(f"user-data-dir={user_data_dir_path}")
        chrome_options.add_argument(f"profile-directory={profile_name}")
        #chrome_options.add_argument("--disable-popup-blocking") # Útil com perfis existentes

    # Outras opções
    # chrome_options.add_argument("--headless") # Headless com perfil pode ser complicado
    # chrome_options.add_argument("--disable-gpu")

    service = Service(ChromeDriverManager().install())
    try:
        driver = webdriver.Chrome(service=service, options=chrome_options)
        print("WebDriver iniciado com sucesso.")
        return driver
    except Exception as e:
        print(f"Erro ao iniciar o WebDriver: {e}")
        if use_profile and "user data directory is already in use" in str(e).lower():
            print("ERRO: O diretório de dados do usuário (perfil) já está em uso.")
            print("Feche todas as instâncias do Google Chrome que estão usando este perfil e tente novamente.")
        return None

def edge_driver(download_path=None, use_profile=False, profile_name="Default"):
    """
    Função que retorna o edgedriver.
    
    Args:
        download_path (str, optional): Caminho do download.
        use_profile (bool, optional): Se True, tenta usar o perfil especificado diretamente.
        profile_name (str, optional): Nome da pasta do perfil (ex: "Profile 1", "Default").
        copy_profile_data (bool, optional): Se True, copia dados essenciais do perfil para um perfil temporário.

    Returns:
        WebDriver: Instância do webdriver Microsoft Edge.
    """
    if download_path is None:
        download_path = config.get_download_path()
    
    edge_options = EdgeOptions()
    prefs = {
        'download.default_directory': download_path,
        'download.prompt_for_download': False,
        'directory_upgrade': True,
        'profile.default_content_setting_values.notifications': 2  # Bloqueia notificações
    }
    edge_options.add_experimental_option('prefs', prefs)
    edge_options.add_experimental_option('excludeSwitches', ['enable-automation', 'enable-logging'])
    edge_options.add_argument("--log-level=3")
    
    # Opções para melhorar a estabilidade
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--start-maximized")
    
    # Caminho para o diretório de perfis do Edge
    user_data_dir_path = r"C:\Users\GNA\AppData\Local\Microsoft\Edge\User Data"

    if use_profile:
        # Usar perfil existente diretamente
        print(f"Tentando usar o perfil Edge: User Data Dir='{user_data_dir_path}', Profile='{profile_name}'")
        print("CERTIFIQUE-SE DE QUE NENHUMA INSTÂNCIA DO EDGE ESTEJA USANDO ESTE PERFIL!")
        edge_options.add_argument(f"--user-data-dir={user_data_dir_path}")
        edge_options.add_argument(f"--profile-directory={profile_name}")
    
    # Configurações adicionais úteis
    edge_options.add_argument("--disable-popup-blocking")
    edge_options.add_argument("--disable-extensions")
    
    # Inicia o EdgeDriver com as opções configuradas
    service = EdgeService(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=edge_options)

    return driver


def edge_driver02(download_path=None, use_profile=False, profile_name="Default"):
    """Funcao que retorna o edgedriver para o desenvolvimento do RPA selenium
    
    Versão melhorada para resolver problemas com múltiplos downloads
    e evitar travamentos na segunda tela de download.

    Args:
        download_path (str, optional): caminho do download para configurar o webdriver. 
                                      Se None, usa o valor padrão de config.get_download_path().
        use_profile (bool, optional): Se True, tenta usar o perfil especificado diretamente.
        profile_name (str, optional): Nome da pasta do perfil (ex: "Profile 1", "Default").

    Returns:
        WebDriver: webdriver microsoft edge configurado com opções avançadas
    """
    try:
        # Tentar matar processos do Edge existentes para evitar conflitos
        try:
            kill_edge_processes()
        except:
            print("Aviso: Não foi possível matar processos do Edge.")
        
        # Definir caminho de download se não foi especificado
        if download_path is None:
            download_path = config.get_download_path()
            
        print(f"Iniciando configuração do Edge Driver com download_path: {download_path}")
        
        # Configurando as opções do navegador
        edge_options = EdgeOptions()

        ### MATEUS, ATENÇÃO, A LINHA ABAIXO ESTÁ DEPRECADA.
        # O DeepSeek diz o seguinte:
        # This error occurs because the use_chromium attribute doesn't exist in Selenium's Edge Options. Since Microsoft Edge is now Chromium-based by default (since 2020), this setting is no longer needed.
        #edge_options.use_chromium = True  # Garantir compatibilidade com Chromium
        
        # Configurações críticas para download direto (sem janela de diálogo)
        edge_options.add_argument('--disable-popup-blocking')
        edge_options.add_argument('--safebrowsing-disable-download-protection')
        edge_options.add_argument('--disable-extensions')
        edge_options.add_argument('--disable-gpu')
        edge_options.add_argument('--no-sandbox')
        edge_options.add_argument('--disable-dev-shm-usage')
        edge_options.add_argument('--log-level=3')
        edge_options.add_argument('--start-maximized')
        
        # Desativar recursos relacionados a download
        edge_options.add_argument('--disable-features=DownloadBubble,DownloadBubbleV2')
        
        # Caminho para o diretório de perfis do Edge
        user_data_dir_path = r"C:\Users\GNA\AppData\Local\Microsoft\Edge\User Data"

        if use_profile:
            # Usar perfil existente diretamente
            print(f"Tentando usar o perfil Edge: User Data Dir='{user_data_dir_path}', Profile='{profile_name}'")
            print("CERTIFIQUE-SE DE QUE NENHUMA INSTÂNCIA DO EDGE ESTEJA USANDO ESTE PERFIL!")
            edge_options.add_argument(f"--user-data-dir={user_data_dir_path}")
            edge_options.add_argument(f"--profile-directory={profile_name}")
        
        # Configurações avançadas para downloads AUTOMÁTICOS (sem prompt)
        prefs = {
            'download.default_directory': os.path.abspath(download_path),
            'download.prompt_for_download': False,
            'download.directory_upgrade': True,
            'safebrowsing.enabled': False,  # Desabilitando para evitar bloqueios de segurança
            'profile.default_content_settings.popups': 0,
            'download.default_directory_upgrade': True,
            'safebrowsing.disable_download_protection': True,
            'plugins.always_open_pdf_externally': True,
            'browser.download.manager.showWhenStarting': False,
            'profile.default_content_setting_values.notifications': 2,  # Bloqueia notificações
            'profile.default_content_setting_values.automatic_downloads': 1,  # Permitir downloads automáticos
            'download.extensions_to_open': '',  # Não abrir nenhuma extensão após o download
            'browser.helperApps.neverAsk.saveToDisk': 'application/pdf,application/vnd.ms-excel,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/csv,application/zip,application/octet-stream,text/plain,application/xls,application/excel,application/x-excel,application/x-msexcel'
        }
        edge_options.add_experimental_option('prefs', prefs)
        
        # Desabilitar logs e sinais de automação
        edge_options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])

        print("Instalando EdgeChromiumDriver...")
        # Inicializando o Service
        service = EdgeService(EdgeChromiumDriverManager().install())
        print("EdgeChromiumDriver instalado com sucesso.")

        # Inicializando o WebDriver 
        print("Iniciando o WebDriver...")
        driver = webdriver.Edge(service=service, options=edge_options)
        print("WebDriver iniciado com sucesso.")
        
        # Configurar zoom para melhor visualização
        print("Configurando zoom...")
        driver.execute_script("document.body.style.zoom='80%'")
        
        # Configurar comportamento de download avançado via CDP
        # Esta é a configuração CRÍTICA para download direto sem janelas
        print("Configurando comportamento de download via CDP...")
        driver.execute_cdp_cmd('Page.setDownloadBehavior', {
            'behavior': 'allow',
            'downloadPath': os.path.abspath(download_path)
        })
        
        # Função auxiliar melhorada para lidar com diálogos que possam surgir
        def handle_download_dialog():
            """Função para lidar com diálogos residuais após download"""
            try:
                # Verifica por qualquer botão OK
                buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'OK')]")
                if buttons:
                    print(f"Encontrados {len(buttons)} botões OK na tela. Clicando...")
                    driver.execute_script("arguments[0].click();", buttons[0])
                    return True
            except:
                pass
                
            return False
        
        # Adiciona a função auxiliar ao driver para uso posterior
        driver.handle_download_dialog = handle_download_dialog
        
        # Configurar timeout para carregamento de página
        print("Configurando timeouts...")
        driver.set_page_load_timeout(180)  # 3 minutos
        driver.set_script_timeout(180)
        
        # Sobrescrever o método quit para garantir limpeza
        original_quit = driver.quit
        def enhanced_quit():
            try:
                original_quit()
                print("Driver encerrado com sucesso.")
            except:
                print("Erro ao encerrar driver. Tentando matar processos...")
                try:
                    kill_edge_processes()
                except:
                    pass
        
        # Substituir o método quit
        driver.quit = enhanced_quit
        
        print(f"Navegador configurado com sucesso para download direto. Diretório: {download_path}")
        if use_profile:
            print(f"Usando perfil: {profile_name}")
        
        # Pequena pausa para garantir inicialização completa
        time.sleep(2)
        
        return driver
    except Exception as e:
        print(f"Erro ao configurar navegador Edge: {str(e)}")
        import traceback
        traceback.print_exc()
        try:
            kill_edge_processes()
        except:
            pass
        raise 

def firefox_driver(download_path=None, use_profile=True, profile_name="Marcelo_VD+"):
    """
    Função que retorna o firefoxdriver para automação web com Selenium.
    
    O Firefox geralmente é mais estável para determinadas operações, principalmente
    relacionadas a downloads, por ter uma arquitetura diferente do Edge e Chrome.
    
    Args:
        download_path (str, optional): Caminho para salvar downloads. Se None, usa o valor padrão.
        use_profile (bool, optional): Se True, tenta usar um perfil existente do Firefox.
        profile_name (str, optional): Nome do perfil a ser usado (ex: "default", "Marcelo_VD+").
        
    Returns:
        WebDriver: Instância configurada do Firefox WebDriver
    """
    try:
        # Tentar matar processos do Firefox existentes para evitar conflitos
        try:
            # No Windows
            subprocess.run(['taskkill', '/f', '/im', 'firefox.exe'], 
                          stdout=subprocess.DEVNULL, 
                          stderr=subprocess.DEVNULL)
            print("Processos do Firefox encerrados com sucesso.")
            time.sleep(2)
        except:
            print("Aviso: Não foi possível matar processos do Firefox.")
        
        # Definir caminho de download se não foi especificado
        if download_path is None:
            download_path = config.get_download_path()
            
        print(f"Iniciando configuração do Firefox Driver com download_path: {download_path}")
        
        # Configurar opções do Firefox
        firefox_options = FirefoxOptions()
        
        # Perfil específico conforme print
        if use_profile:
            if profile_name == "Marcelo_VD+":
                # Caminho fixo para o perfil Marcelo_VD+ conforme mostrado no print
                marcelo_profile_path = r"C:\Users\GNA\AppData\Roaming\Mozilla\Firefox\Profiles\bwi8ezrs.Marcelo_VD+"
                
                if os.path.exists(marcelo_profile_path):
                    print(f"Usando perfil específico: {marcelo_profile_path}")
                    from selenium.webdriver.firefox.firefox_profile import FirefoxProfile
                    firefox_profile = FirefoxProfile(marcelo_profile_path)
                    firefox_options.profile = firefox_profile
                else:
                    print(f"Perfil específico não encontrado em: {marcelo_profile_path}")
                    print("Verificando outras opções de perfil...")
                    # Procurar em outra localização ou criar um novo perfil
                    
                    # Procurar por perfis que contenham "Marcelo_VD+" no nome
                    firefox_profile_path = r"C:\Users\GNA\AppData\Roaming\Mozilla\Firefox\Profiles"
                    if os.path.exists(firefox_profile_path):
                        profiles = [d for d in os.listdir(firefox_profile_path) 
                                  if os.path.isdir(os.path.join(firefox_profile_path, d)) 
                                  and "Marcelo_VD+" in d]
                        
                        if profiles:
                            profile_dir = profiles[0]  # Usar o primeiro perfil encontrado
                            profile_path = os.path.join(firefox_profile_path, profile_dir)
                            print(f"Perfil alternativo encontrado: {profile_path}")
                            firefox_profile = FirefoxProfile(profile_path)
                            firefox_options.profile = firefox_profile
                        else:
                            print("Nenhum perfil com 'Marcelo_VD+' encontrado. Criando perfil temporário.")
            else:
                # Suporte para outro perfil especificado pelo usuário
                firefox_profile_path = r"C:\Users\GNA\AppData\Roaming\Mozilla\Firefox\Profiles"
                if os.path.exists(firefox_profile_path):
                    profiles = [d for d in os.listdir(firefox_profile_path) 
                              if os.path.isdir(os.path.join(firefox_profile_path, d)) 
                              and profile_name in d]
                    
                    if profiles:
                        profile_dir = profiles[0]
                        profile_path = os.path.join(firefox_profile_path, profile_dir)
                        print(f"Usando perfil: {profile_path}")
                        from selenium.webdriver.firefox.firefox_profile import FirefoxProfile
                        firefox_profile = FirefoxProfile(profile_path)
                        firefox_options.profile = firefox_profile
                    else:
                        print(f"Perfil {profile_name} não encontrado. Criando perfil temporário.")
        
        # Configurar preferências de download
        firefox_options.set_preference("browser.download.folderList", 2)  # 0-desktop, 1-downloads padrão, 2-especificado
        firefox_options.set_preference("browser.download.manager.showWhenStarting", False)
        firefox_options.set_preference("browser.download.dir", os.path.abspath(download_path))
        firefox_options.set_preference("browser.helperApps.neverAsk.saveToDisk", 
                                      "application/pdf,application/vnd.ms-excel,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/csv,application/zip,application/octet-stream,text/plain,application/xls,application/excel,application/x-excel,application/x-msexcel")
        firefox_options.set_preference("browser.download.manager.showAlertOnComplete", False)
        firefox_options.set_preference("browser.download.manager.closeWhenDone", True)
        firefox_options.set_preference("browser.download.panel.shown", False)
        firefox_options.set_preference("pdfjs.disabled", True)  # Desabilitar o visualizador de PDF integrado
        
        # Configurações para evitar problemas com downloads
        firefox_options.set_preference("browser.helperApps.alwaysAsk.force", False)
        firefox_options.set_preference("browser.download.manager.alertOnEXEOpen", False)
        firefox_options.set_preference("browser.download.manager.focusWhenStarting", False)
        firefox_options.set_preference("browser.download.manager.useWindow", False)
        firefox_options.set_preference("browser.download.manager.showAlertOnComplete", False)
        
        # Configurações adicionais para uma melhor experiência
        firefox_options.set_preference("browser.tabs.warnOnClose", False)
        firefox_options.set_preference("browser.sessionstore.resume_session_once", False)
        firefox_options.set_preference("browser.sessionstore.resuming_after_os_restart", False)
        
        # Instalar o GeckoDriver
        print("Instalando GeckoDriver...")
        service = FirefoxService(GeckoDriverManager().install())
        print("GeckoDriver instalado com sucesso.")
        
        # Inicializar o WebDriver
        print("Iniciando o WebDriver Firefox...")
        driver = webdriver.Firefox(service=service, options=firefox_options)
        print("WebDriver Firefox iniciado com sucesso.")
        
        # Configurar tamanho da janela e zoom
        driver.maximize_window()
        
        # Configurar timeout para carregamento de página
        driver.set_page_load_timeout(180)  # 3 minutos
        driver.set_script_timeout(180)
        
        # Função auxiliar para lidar com diálogos residuais
        def handle_download_dialog():
            """Função para lidar com diálogos residuais após download no Firefox"""
            try:
                # Firefox tem menos diálogos, mas vamos tentar verificar por botões
                buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'OK') or contains(text(), 'Salvar')]")
                if buttons:
                    print(f"Encontrados {len(buttons)} botões na tela. Clicando...")
                    driver.execute_script("arguments[0].click();", buttons[0])
                    return True
            except:
                pass
            return False
        
        # Adicionar função ao driver
        driver.handle_download_dialog = handle_download_dialog
        
        # Sobrescrever método quit para garantir encerramento adequado
        original_quit = driver.quit
        def enhanced_quit():
            try:
                original_quit()
                print("Driver Firefox encerrado com sucesso.")
            except:
                print("Erro ao encerrar driver Firefox. Tentando matar processos...")
                try:
                    subprocess.run(['taskkill', '/f', '/im', 'firefox.exe'], 
                                  stdout=subprocess.DEVNULL, 
                                  stderr=subprocess.DEVNULL)
                except:
                    pass
        
        # Substituir método quit
        driver.quit = enhanced_quit
        
        print(f"Firefox configurado com sucesso para download direto. Diretório: {download_path}")
        if use_profile:
            print(f"Usando perfil: {profile_name}")
        time.sleep(1)  # Pausa para garantir inicialização completa
        
        return driver
    except Exception as e:
        print(f"Erro ao configurar navegador Firefox: {str(e)}")
        import traceback
        traceback.print_exc()
        try:
            subprocess.run(['taskkill', '/f', '/im', 'firefox.exe'], 
                          stdout=subprocess.DEVNULL, 
                          stderr=subprocess.DEVNULL)
        except:
            pass
        raise 
