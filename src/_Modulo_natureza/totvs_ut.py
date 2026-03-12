from pywinauto.application import Application
from pywinauto.keyboard import send_keys
from pywinauto import Desktop
from _Modulo_natureza import config
from datetime import datetime, timedelta
import time
import os
import subprocess
import ctypes
import locale

def abrirTotvs(tipoTotvs):

    # Inicie o Desktop
    desktop = Desktop(backend="uia")
    windll = ctypes.windll.kernel32
    linguagem = locale.windows_locale[windll.GetUserDefaultUILanguage()]

    if(linguagem == 'pt_BR'):
        title_reg = u".*Sem nome - Perfil 1 — Microsoft​ Edge"
        warn_install = '.*Execução de Aplicativo - Aviso de Segurança'
        dw_install = '.*Baixando TOTVS Franquias e Redes - Retaguarda'
    elif(linguagem == 'en_US'):
        title_reg = u".*Untitled - Profile 1 - Microsoft​ Edge"
        warn_install = '.*Application Run - Security Warning'
        dw_install = '.*Downloading TOTVS Franquias e Redes - Retaguarda'
    else:
        print('Linguagem do sistema não suportada.')

    try:
        janela = desktop.window(title_re = title_reg)
        janela.close()
        janela2 = desktop.window(title_re = '.*TOTVS Franquias e Redes - Retaguarda')
        janela2.close()
    except Exception:
        print('JANELA NAO ENCONTRADA')
        pass

    #os.system('cmd /c "rundll32 dfshim CleanOnlineAppCache"')
    if tipoTotvs == "Varejo":
        fileURL = 'C:\Automacao\Comum\AbreTotvs_Varejo.url'
    elif tipoTotvs == "QDB":
        fileURL = 'C:\Automacao\Comum\AbreTotvs_QDB.url'
    return_code = subprocess.run(fileURL, shell=True)
    print(return_code)

    time.sleep(30)
    Edge = Application(backend='uia').connect(title_re = title_reg)
    Edge[Edge.windows()[0]]['Button18'].invoke()

    time.sleep(5)
    try:
        Desktop(backend='win32').window(title_re = warn_install).wait('exists', timeout=30)
        app = Application(backend='win32').connect(title_re = warn_install)
        app[warn_install].set_focus()
        app[warn_install].child_window(auto_id="btnInstall").click()
        Desktop(backend="win32").window(title_re = dw_install).wait_not('exists', timeout=600)
    except:
        print('Instalador não iniciado')
        #return(print('Falha ao iniciar o instalador'))
    
    # Abrindo Janela de Login
    Desktop(backend="uia").window(title_re = '.*TOTVS Franquias e Redes - Retaguarda').wait('exists', timeout=60)
    app = Application(backend="uia").connect(title_re = '.*TOTVS Franquias e Redes - Retaguarda')
    time.sleep(10)

    # Referênciando a Janela do TOTVS
    main_page = app['TOTVS Franquias e Redes - Retaguarda']
    main_page.set_focus()
    time.sleep(5)
    main_page.child_window(auto_id="pnlHeader").click_input()
    time.sleep(10)
    main_page.child_window(auto_id="pnlHeader").click_input()
    main_page.wait('enable', time = 600)
    
    # Fazendo Login

    if(tipoTotvs == 'QDB'):
        PraticoQDB = config.get_login_pratico_qdb_params()
        main_page['Pane4'].click()
        time.sleep(10)
        main_page['Pane4'].type_keys(PraticoQDB['user'])
        time.sleep(5)
        main_page['Pane3'].click()
        time.sleep(10)
        main_page['Pane3'].type_keys(PraticoQDB['password'])
        time.sleep(10)
        main_page['Pane3'].click()

        #Clicar em ok
        main_page['&Ok'].click()

        time.sleep(10)

        # Selecionar Dominio e Unidade
        main_page['Pane3'].type_keys("%{DOWN}")
        main_page.child_window(title="CENTRAL 10145", control_type="ListItem").invoke()
        
        # time.sleep(2)

        # main_page['Pane2'].type_keys("%{DOWN}")
        # main_page.child_window(title="CENTRAL 10145", control_type="ListItem").invoke()

    elif(tipoTotvs == 'Varejo'):
        PraticoBoti = config.get_login_pratico_boti_params()
        main_page['Pane4'].type_keys(PraticoBoti['user'])
        main_page['Pane3'].type_keys(PraticoBoti['password'])

        #Clicar em ok
        main_page['&Ok'].click()

        time.sleep(2)

        # Selecionar Dominio e Unidade
        main_page['Pane3'].type_keys("%{DOWN}")
        main_page.child_window(title="CENTRAL 990000103", control_type="ListItem").invoke()

        # time.sleep(2)
        
        # main_page['Pane2'].type_keys("CENTRAL 990000103")

    #Clicar em ok
    main_page['&Ok'].click()
    
    time.sleep(15)
    # Tratando jenala de erro se aparecer
    try:
        janela = Desktop(backend = 'uia').window(title_re = '.*TOTVS Franquias e Redes - Retaguarda', class_name = '#32770')
        janela['OK'].click()
        time.sleep(3)
        Desktop(backend="uia").window(title_re = '.*TOTVS Franquias e Redes - Retaguarda').wait('exists', timeout=90)
        Desktop(backend="uia").window(title_re = '.*TOTVS Franquias e Redes - Retaguarda').set_focus()
    except:
        pass
    
# Função de fazer download

def dw_excel(sufix, distin, path):
    
    # Inicie o Desktop
    windll = ctypes.windll.kernel32
    linguagem = locale.windows_locale[windll.GetUserDefaultUILanguage()]

    # Caminho e nome do arquivo
    data_atual = datetime.now().strftime("%d%m%Y")
    dw =  path
    nome_arquivo = dw + '\\' + sufix + '_' + distin + '_' + data_atual + '.xlsx'
    time.sleep(10)
    if(linguagem == 'pt_BR'):
        aba_salvar = '.*Salvar como'
        salva_btn = 'Salvar'
    elif(linguagem == 'en_US'):
        aba_salvar = '.*Save as'
        salva_btn = 'Save'
    else:
        print('Linguagem do sistema não suportada.')


    Salvar = Desktop(backend = 'win32').window(title_re = aba_salvar)
    Salvar['Edit2'].click_input()
    Salvar['Edit'].type_keys(nome_arquivo)
    Salvar[salva_btn].click()


