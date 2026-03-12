from pywinauto.application import Application
from pywinauto.keyboard import send_keys
from pywinauto import Desktop
from _Modulo_natureza import config
from datetime import datetime
import time
import os
import subprocess
import ctypes
import locale

def obter_strings_por_idioma():
    windll = ctypes.windll.kernel32
    linguagem = locale.windows_locale[windll.GetUserDefaultUILanguage()]
    if linguagem == 'pt_BR':
        return {
            'title_reg': u".*Sem nome - Perfil 1 — Microsoft​ Edge",
            'warn_install': '.*Execução de Aplicativo - Aviso de Segurança',
            'dw_install': '.*Baixando TOTVS Franquias e Redes - Retaguarda',
            'aba_salvar': '.*Salvar como',
            'salva_btn': 'Salvar'
        }
    elif linguagem == 'en_US':
        return {
            'title_reg': u".*Untitled - Profile 1 - Microsoft​ Edge",
            'warn_install': '.*Application Run - Security Warning',
            'dw_install': '.*Downloading TOTVS Franquias e Redes - Retaguarda',
            'aba_salvar': '.*Save as',
            'salva_btn': 'Save'
        }
    else:
        raise ValueError('Linguagem do sistema não suportada.')

def abrirTotvs(tipoTotvs):
    strings = obter_strings_por_idioma()
    desktop = Desktop(backend="uia")

    try:
        for title in [strings['title_reg'], '.*TOTVS Franquias e Redes - Retaguarda']:
            janela = desktop.window(title_re=title)
            if janela.exists():
                janela.close()
    except Exception as e:
        print(f'JANELAS NAO ENCONTRADAS: {e}')

    fileURL = os.path.join('C:\\Automacao\\Comum', f'AbreTotvs_{tipoTotvs}.url')
    subprocess.run(fileURL, shell=True)

    time.sleep(5)
    Edge = Application(backend='uia').connect(title_re=strings['title_reg'])
    Edge[Edge.windows()[0]]['Button18'].invoke()

    try:
        Desktop(backend='win32').window(title_re=strings['warn_install']).wait('exists', timeout=45)
        app = Application(backend='win32').connect(title_re=strings['warn_install'])
        app[strings['warn_install']].set_focus()
        app[strings['warn_install']].child_window(auto_id="btnInstall").click()
        time.sleep(5)
        Desktop(backend="win32").window(title_re=strings['dw_install']).wait_not('exists', timeout=600)
    except Exception as e:
        print(f'Falha ao iniciar o instalador: {e}')
        pass

    Desktop(backend="uia").window(title_re='.*TOTVS Franquias e Redes - Retaguarda').wait('exists', timeout=80)
    app = Application(backend="uia").connect(title_re='.*TOTVS Franquias e Redes - Retaguarda')
    main_page = app['TOTVS Franquias e Redes - Retaguarda']
    main_page.set_focus()
    main_page['Button1'].click()
    time.sleep(5)

    login(tipoTotvs, main_page)

def login(tipoTotvs, main_page):
    login_data = config.get_login_pratico_qdb_params() if tipoTotvs == 'QDB' else config.get_login_pratico_boti_params()
    main_page['Pane4'].type_keys(login_data['user'])
    main_page['Pane3'].type_keys(login_data['password'])
    main_page['&Ok'].click()
    time.sleep(2)
    main_page['Pane3'].type_keys("%{DOWN}")
    send_keys('{END}' if tipoTotvs == 'Varejo' else 'CENTRAL 10145')
    main_page.child_window(title="CENTRAL 10145" if tipoTotvs == 'QDB' else "CENTRAL 990000103", control_type="ListItem").invoke()
    main_page['&Ok'].click()
    time.sleep(20)

def dw_excel(sufix, distin, path):
    strings = obter_strings_por_idioma()
    nome_arquivo = os.path.join(path, f'{sufix}_{distin}_{datetime.now().strftime("%d%m%Y")}.xlsx')
    
    Salvar = Desktop(backend='win32').window(title_re=strings['aba_salvar'])
    Salvar['Edit2'].click_input()
    Salvar['Edit'].type_keys(nome_arquivo)
    Salvar[strings['salva_btn']].click()
