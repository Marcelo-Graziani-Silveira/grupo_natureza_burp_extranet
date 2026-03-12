from _Modulo_natureza import config as c
from _Modulo_natureza import element_interactions as element
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from _Modulo_natureza import file_interactions as f
from selenium.webdriver.common.by import By
from datetime import datetime, timedelta
from selenium.common.exceptions import TimeoutException
import random
import time
import os

# --- IMPORT DA SUA CLASSE DE NOTIFICAÇÃO ---
# Isso garante que estamos usando a configuração oficial do projeto (Gmail/OAuth)
from _Modulo_natureza.notifications.interfaces import EmailNotificationInterface
# -------------------------------------------

meses_indices = {
    "janeiro": 0, "fevereiro": 1, "março": 2, "abril": 3, "maio": 4, "junho": 5,
    "julho": 6, "agosto": 7, "setembro": 8, "outubro": 9, "novembro": 10, "dezembro": 11
}

meses_traducao = {
    "january": "janeiro",
    "february": "fevereiro",
    "march": "março",
    "april": "abril",
    "may": "maio",
    "june": "junho",
    "july": "julho",
    "august": "agosto",
    "september": "setembro",
    "october": "outubro",
    "november": "novembro",
    "december": "dezembro",
}

#-----caminho de download de arquivos padrao definido para o navegador
download_path = c.get_download_path()

#-----Inserir dados de login
login = c.get_login_extranet_params()
login_op = c.get_login_extranet_op_params()

# --- FUNÇÃO HELPER PARA ENVIO DE ALERTA USANDO SUA CLASSE ---
def enviar_alerta_glpi(robo_nome, data_erro, erro_detalhe):
    """
    Envia alerta para GLPI usando a infraestrutura existente (EmailNotificationInterface).
    """
    try:
        notificador = EmailNotificationInterface()
        
        destinatarios = "glpi@gruponatureza.com.br"
        assunto = f"FALHA NA CARGA/EXECUÇÃO DA AUTOMAÇÃO - {robo_nome} - {data_erro}"
        
        conteudo = f"""
        <h3>Alerta de Falha Parcial na Automação</h3>
        <p><b>Robô Origem:</b> {robo_nome}</p>
        <p><b>Data Afetada:</b> {data_erro}</p>
        <p><b>Erro:</b> O botão de exportação não ficou disponível (Timeout) ou ocorreu erro no download.</p>
        <p><b>Detalhe Técnico:</b> {erro_detalhe}</p>
        <br>
        <p><i>O robô ignorou esta data e continuou o processamento dos dias seguintes.</i></p>
        """
        
        # Envia usando o método da sua interface
        sucesso = notificador.send_notification(destinatarios, assunto, conteudo)
        
        if sucesso:
            print(f">>> E-mail de alerta enviado para {destinatarios}")
        else:
            print(f">>> Falha ao enviar e-mail (verificar logs do notificator)")
            
    except Exception as e:
        print(f">>> ERRO CRÍTICO ao tentar instanciar notificador: {e}")
# ------------------------------------------------------------

def login_gera(driver, op = False):
    driver.get(r'https://extranet.grupoboticario.com.br')
    driver.delete_all_cookies()
    driver.maximize_window()
    driver.refresh()
    time.sleep(5)
    tentativas = 0
    while True:
        #Inserir dados de login
        try:
            if op:
                #Inserir dados de login
                driver.find_element(By.XPATH, '//*[@id="signInName"]').send_keys(login_op['user'])
                time.sleep(1)
                driver.find_element(By.XPATH, '//*[@id="password"]').send_keys(login_op['password'])
                time.sleep(3)
            else:
                #Inserir dados de login
                driver.find_element(By.XPATH, '//*[@id="signInName"]').send_keys(login['user'])
                time.sleep(1)
                driver.find_element(By.XPATH, '//*[@id="password"]').send_keys(login['password'])
                time.sleep(3)
            break
        except:
            if tentativas < 5:
                tentativas = tentativas + 1
                print('ESPERANDO CARREGAR PÁGINA')
                time.sleep(15)
            else:
                c.raise_exception('QUANTIDADE DE TENTATIVAS EXCEDIDA')
                
    #-----Clicar em entrar
    try:
        # Espere até que o elemento seja clicável (boa prática)
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "next"))
        )
        next_button.click()
        print("Botão 'Entrar' clicado com sucesso usando By.ID.")
    except Exception as e:
        print(f"Erro ao clicar no botão: {e}")
    #time.sleep(60)

    #-----remover pop-up
    element.remove(driver, '//*[@id="onetrust-banner-sdk"]')

#-----Preenchendo calendario d-1

def preenche_calendario(driver):
    wait = WebDriverWait(driver, 10)
    # Abrindo calendário
    driver.find_element(By.CSS_SELECTOR, '.flora--c-gqwkJN.flora--c-gqwkJN-ifhHQaW-css').click()

    # Obtém a data atual e calcula o início do mês e ontem
    hoje = datetime.now()
    ontem = hoje - timedelta(days=1)
    inicio_mes = hoje.replace(day=1)

    # Selecionar mês e ano no calendário

    # Ajustar o ano no seletor, se necessário
    ano_seletor = Select(wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".rdrYearPicker select"))))
    ano_seletor.select_by_value(str(ontem.year))

    # Ajustar o mês no seletor, se necessário
    mes_seletor = Select(wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".rdrMonthPicker select"))))
    mes_seletor.select_by_value(str(ontem.month - 1))  # Meses em JavaScript são 0-indexados

    # Identificar o primeiro dia do mês
    dias_calendario = driver.find_elements(By.CSS_SELECTOR, ".rdrDay")  # Seleciona todos os dias visíveis

    # Variáveis para armazenar o início e o final
    dia_inicio = None
    dia_fim = None

    for dia in dias_calendario:
        try:
            # Verifica se o dia está habilitado (não é passivo ou desativado)
            if "rdrDayDisabled" not in dia.get_attribute("class") and "rdrDayPassive" not in dia.get_attribute("class"):
                dia_numero = dia.find_element(By.CSS_SELECTOR, ".rdrDayNumber span").text
                if int(dia_numero) == inicio_mes.day:
                    dia_inicio = dia  # Armazena o elemento do primeiro dia
                if int(dia_numero) == ontem.day:
                    dia_fim = dia  # Armazena o elemento do último dia
        except Exception as e:
            print(f"Erro ao processar o dia: {e}")
    # Clicar no início e no final, se encontrados
    if dia_inicio:
        dia_inicio.click()
    else:
        print("Erro: Não foi possível localizar o primeiro dia do mês.")

    if dia_fim:
        dia_fim.click()
    else:
        print("Erro: Não foi possível localizar o último dia válido.")

def aguardar_intervalo(min_seg=2, max_seg=5):
    time.sleep(random.uniform(min_seg, max_seg))

def rolar_elemento_ate_o_final_seguro(driver, seletor_css, seletor_elemento_esperado=None, tempo_limite_espera=10):
    try:
        elemento = WebDriverWait(driver, tempo_limite_espera).until(EC.presence_of_element_located((By.CSS_SELECTOR, seletor_css)))
        driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", elemento)
        if seletor_elemento_esperado: 
            WebDriverWait(driver, tempo_limite_espera).until(EC.presence_of_element_located((By.CSS_SELECTOR, seletor_elemento_esperado)))
    except Exception as e: 
        print(f"Erro ao rolar elemento: {e}")

# Preenche o calendario de acordo com a data inicial e final dada
def preenche_calendario_datas(driver, data_inicial, data_final):
    """
    Preenche o calendário com as datas inicial e final fornecidas.
    Corrigido para evitar erro de 'value: -1' em Janeiro.
    """
    wait = WebDriverWait(driver, 10)
    aguardar_intervalo()

    # Abrindo calendário com retry
    try:
        driver.find_element(By.CSS_SELECTOR, '.flora--c-gqwkJN.flora--c-gqwkJN-ifhHQaW-css').click()
    except:
        time.sleep(2)
        driver.find_element(By.CSS_SELECTOR, '.flora--c-gqwkJN.flora--c-gqwkJN-ifhHQaW-css').click()

    aguardar_intervalo()

    # Selecionar ano da data inicial
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".rdrYearPicker select")))
    ano_seletor = Select(driver.find_element(By.CSS_SELECTOR, ".rdrYearPicker select"))
    ano_seletor.select_by_value(str(data_inicial.year))
    aguardar_intervalo()

    # --- CORREÇÃO DO MÊS (EVITAR ERRO NO JANEIRO) ---
    # Obtém índice do mês alvo (0 a 11)
    nome_mes_ingles = data_inicial.strftime("%B").lower()
    nome_mes_pt = meses_traducao[nome_mes_ingles]
    indice_mes_alvo = meses_indices[nome_mes_pt]

    # Se for Janeiro (0), seleciona Fevereiro (1) temporariamente
    # Se for outro mês, seleciona o anterior.
    if indice_mes_alvo == 0:
        indice_mes_temp = 1
    else:
        indice_mes_temp = indice_mes_alvo - 1

    # Seleciona mês temporário para forçar refresh
    mes_seletor = Select(driver.find_element(By.CSS_SELECTOR, ".rdrMonthPicker select"))
    mes_seletor.select_by_value(str(indice_mes_temp))
    aguardar_intervalo(min_seg=0.5, max_seg=1.5)

    # Seleciona o mês correto (Alvo)
    mes_seletor = Select(driver.find_element(By.CSS_SELECTOR, ".rdrMonthPicker select"))
    mes_seletor.select_by_value(str(indice_mes_alvo))
    aguardar_intervalo()
    # ------------------------------------------------

    # Encontrar dias visíveis no calendário
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".rdrMonth")))
    meses_visiveis = driver.find_elements(By.CSS_SELECTOR, ".rdrMonth")

    dia_inicio = None
    dia_fim = None
    nome_mes_inicial = nome_mes_pt

    for mes in meses_visiveis:
        try:
            texto_mes_tela = mes.find_element(By.CSS_SELECTOR, ".rdrMonthName").text.strip().lower()
        except:
            continue

        if texto_mes_tela == nome_mes_inicial:
            dias = mes.find_elements(By.CSS_SELECTOR, ".rdrDay:not(.rdrDayPassive)")
            for dia in dias:
                try:
                    dia_numero = int(dia.find_element(By.CSS_SELECTOR, ".rdrDayNumber span").text)
                    if dia_numero == data_inicial.day and not dia_inicio:
                        dia_inicio = dia
                    if dia_numero == data_final.day and not dia_fim:
                        dia_fim = dia
                except Exception as e:
                    print(f"Erro ao processar o dia: {e}")
            break

    if dia_inicio:
        dia_inicio.click()
        print("Data inicial selecionada.")
    else:
        print("Erro: Não foi possível localizar a data inicial.")

    if dia_fim:
        dia_fim.click()
        print("Data final selecionada.")
    else:
        print("Erro: Não foi possível localizar a data final.")

#-----Extração geral
def extrai_gera(driver, link, id_aba, rel_nome, path_rel, path, download_path = download_path):
    wait = WebDriverWait(driver, 10)
    driver.get(link)
    time.sleep(30)
    # Preenche o calendario d-1
    #preenche_calendario(driver)

    try:
        # Aguarda o botão de fechar aparecer por até 5 segundos (tempo curto)
        botao_fechar = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Fechar']")))
        
        # Clica no botão para fechar o helper
        botao_fechar.click()
        print("Helper fechado com sucesso.")
    except:
        # Caso o botão não apareça, continua sem erro
        print("Helper não encontrado, continuando o script normalmente.")

    # Reduz o zoom da página para 80%
    driver.execute_script("document.body.style.zoom='50%'")
    time.sleep(5)

    # Clica em exportar
    driver.find_element(By.CSS_SELECTOR, '[data-testid="button-export"]').click()

    modal = wait.until(EC.visibility_of_element_located((By.ID, "modal-export-content")))
    
    # Verifica se id_abas é uma lista
    if isinstance(id_aba, list):
        for aba in id_aba:
            # Localiza e clica no botão da aba exportada
            try:
                # Identifica o botão pelo ID
                botao_performance = modal.find_element(By.ID, aba)
                botao_performance.click()
                print("Botão aba clicado com sucesso.")
            except Exception as e:
                print(f"Erro ao clicar no botão: {e}")
    else:
        # Localiza e clica no botão da aba exportada
        try:
            # Identifica o botão pelo ID
            botao_performance = modal.find_element(By.ID, id_aba)
            botao_performance.click()
            print("Botão aba clicado com sucesso.") 
        except Exception as e:
            print(f"Erro ao clicar no botão: {e}")

    #  Confirma a seleção se 
    try:
        botao_exportar = driver.find_element(By.CSS_SELECTOR, '[data-testid="btn-export-modal"]')
        if botao_exportar.is_enabled():
            botao_exportar.click()
            print("Botão 'Exportar seleção' clicado com sucesso.")
        else:
            print("O botão 'Exportar seleção' está desativado.")
    except Exception as e:
        print(f"Erro ao clicar no botão 'Exportar seleção': {e}")

    f.wait_for_download(download_path=download_path)
    f.wait_for_tmp('.xlsx', download_path=download_path)

    data_formatada = datetime.today().strftime("%m-%Y")

    nome_arquivo = rel_nome + data_formatada + '.xlsx'

    #-----Setando caminho de origem do arquivo
    source = download_path + '\\' + os.listdir(download_path)[0]
    
    #-----Setando destino do arquivo baixado
    destination = os.path.join(path[path_rel], nome_arquivo)
    
    #-----movendo arquivo
    f.move_file(source, destination)

# Extrai relatórios com base em um intervalo de datas
def extrai_gera_com_calendario(driver, link, id_aba, rel_nome, path_rel, path, data_inicial, data_final, dt_type = 'diario',
                               download_path = download_path):
    
    # Converter as datas de string para datetime, se necessário
    if isinstance(data_inicial, str):
        data_inicial = datetime.strptime(data_inicial, "%Y-%m-%d")
    if isinstance(data_final, str):
        data_final = datetime.strptime(data_final, "%Y-%m-%d")
    
    data_atual = data_inicial

    # Aumentei Wait para 30s
    wait = WebDriverWait(driver, 30)
    driver.get(link)

    time.sleep(30)
    try:
        # Aguarda o botão de fechar aparecer por até 5 segundos (tempo curto)
        botao_fechar = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Fechar']")))
        
        # Clica no botão para fechar o helper
        botao_fechar.click()
        print("Helper fechado com sucesso.")
    except:
        # Caso o botão não apareça, continua sem erro
        print("Helper não encontrado, continuando o script normalmente.")

    # Reduz o zoom da página para 50%
    driver.execute_script("document.body.style.zoom='50%'")
    # Executa o JavaScript para mover o elemento do calendario para o topo
    script = """
    var element = document.querySelector('.flora--c-eCBFlU');  // Seleciona o elemento desejado
    var parent = document.querySelector('.flora--c-gqwkJN.flora--c-gqwkJN-iiGdopc-css');  // Seleciona o contêiner pai exato
    parent.insertBefore(element, parent.firstChild);  // Move o elemento para o início do pai
    """
    driver.execute_script(script)

    # Selecione o elemento pelo seu seletor CSS (Calendario)
    elemento = driver.find_element(By.XPATH, "//div[@class='flora--c-eCBFlU']")

    # Aplique o zoom diretamente no elemento desejado com JavaScript (Diminuir calendario)
    driver.execute_script("arguments[0].style.transform = 'scale(0.5)';", elemento)

    # Alterar o estilo do contêiner via JavaScript (Subir mais o calendario)
    script = """
    document.evaluate("//div[@class='flora--c-lesPJm flora--c-lesPJm-ifxLiAs-css']", document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue.style.height = '1px';  // Modifica a altura do contêiner
    """
    # Executar o script
    driver.execute_script(script)
    
    aguardar_intervalo(min_seg=3, max_seg=6)
    if dt_type == 'diario':
        while data_atual <= data_final:
            # Preenche o calendario
            preenche_calendario_datas(driver, data_inicial= data_atual,data_final= data_atual)
            aguardar_intervalo(min_seg=5, max_seg=8)

            # --- TRATAMENTO DE TIMEOUT (PULAR DIA SE TRAVAR) ---
            try:
                print(f"Aguardando botão exportar para o dia {data_atual.strftime('%d/%m/%Y')}...")
                # Tenta esperar o botão. Se não aparecer em 30s, gera Exception
                botao_exportar_dash = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="button-export"]')))
                time.sleep(1) 
                botao_exportar_dash.click()
            except Exception as e:
                data_str = data_atual.strftime('%d/%m/%Y')
                print(f"⚠️ AVISO: Não foi possível exportar dados para {data_str}.")
                print(f"   Motivo: Botão não ficou disponível (timeout). Pulando para o próximo dia.")
                
                # --- ENVIA EMAIL DE ALERTA USANDO SUA CLASSE ---
                enviar_alerta_glpi(robo_nome=rel_nome, data_erro=data_str, erro_detalhe=str(e))
                # -----------------------------------------------

                # IMPORTANTE: Incrementar o dia e continuar o loop
                data_atual += timedelta(days=1)
                continue
            # ---------------------------------------------------

            try:
                modal = wait.until(EC.visibility_of_element_located((By.ID, "modal-export-content")))
                aguardar_intervalo()
                
                # Verifica se id_abas é uma lista
                if isinstance(id_aba, list):
                    for aba in id_aba:
                        # Localiza e clica no botão da aba exportada
                        try:
                            # Identifica o botão pelo ID
                            botao_performance = modal.find_element(By.ID, aba)
                            botao_performance.click()
                            print("Botão aba clicado com sucesso.")
                        except Exception as e:
                            print(f"Erro ao clicar no botão: {e}")
                else:
                    # Localiza e clica no botão da aba exportada
                    try:
                        # Identifica o botão pelo ID
                        botao_performance = modal.find_element(By.ID, id_aba)
                        botao_performance.click()
                        print("Botão aba clicado com sucesso.") 
                    except Exception as e:
                        print(f"Erro ao clicar no botão: {e}")

                # Confirmar exportação
                botao_exportar_modal = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="btn-export-modal"]')))
                if botao_exportar_modal.is_enabled():
                    botao_exportar_modal.click()
                    print("Botão 'Exportar seleção' clicado com sucesso.")
                else:
                    print("O botão 'Exportar seleção' está desativado.")
            
                f.wait_for_download(download_path=download_path)
                f.wait_for_tmp('.xlsx', download_path=download_path)

                data_formatada = data_atual.strftime("%d-%m-%Y")
                nome_arquivo = rel_nome + data_formatada + '.xlsx'

                #-----Setando caminho de origem do arquivo
                source = download_path + '\\' + os.listdir(download_path)[0]
                
                #-----Setando destino do arquivo baixado
                destination = os.path.join(path[path_rel], nome_arquivo)
                
                #-----movendo arquivo
                f.move_file(source, destination)

                print(f"Data: {data_formatada} extraida.")

            except Exception as e:
                print(f"ERRO durante o download/modal no dia {data_atual.strftime('%d/%m/%Y')}: {e}")
                # Enviar alerta também se falhar no modal/download
                enviar_alerta_glpi(robo_nome=rel_nome, data_erro=data_atual.strftime('%d/%m/%Y'), erro_detalhe=f"Erro no Modal/Download: {str(e)}")

            data_atual += timedelta(days=1)  # Incrementar um dia
            time.sleep(3)

    elif dt_type == 'acumulativo':
        # Preenche o calendario
        preenche_calendario_datas(driver, data_inicial= data_inicial,data_final= data_final)
        aguardar_intervalo(min_seg=5, max_seg=8)

        # --- CORREÇÃO: ESPERA O BOTÃO EXPORTAR (ACUMULATIVO) ---
        print("Aguardando botão exportar (Acumulativo)...")
        botao_exportar_dash = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="button-export"]')))
        time.sleep(1)
        botao_exportar_dash.click()
        # -------------------------------------------------------

        modal = wait.until(EC.visibility_of_element_located((By.ID, "modal-export-content")))
        aguardar_intervalo()

        # Clique na aba específica
        try:
            botao_performance = modal.find_element(By.ID, id_aba)
            botao_performance.click()
            print("Botão da aba clicado com sucesso.")
        except Exception as e:
            print(f"Erro ao clicar no botão da aba: {e}")

        # Confirmar exportação
        try:
            botao_exportar_modal = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="btn-export-modal"]')))
            if botao_exportar_modal.is_enabled():
                botao_exportar_modal.click()
                print("Botão 'Exportar seleção' clicado com sucesso.")
            else:
                print("O botão 'Exportar seleção' está desativado.")
        except Exception as e:
            print(f"Erro ao clicar no botão 'Exportar seleção': {e}")

        f.wait_for_download(download_path=download_path)
        f.wait_for_tmp('.xlsx', download_path=download_path)

        data_formatada = data_final.strftime("%d-%m-%Y")

        nome_arquivo = rel_nome + data_formatada + '_acumulativo' + '.xlsx'

        #-----Setando caminho de origem do arquivo
        source = download_path + '\\' + os.listdir(download_path)[0]
        
        #-----Setando destino do arquivo baixado
        destination = os.path.join(path[path_rel], nome_arquivo)
        
        #-----movendo arquivo
        f.move_file(source, destination)

        print(f"Data: {data_formatada} extraida.")
        data_atual += timedelta(days=1)  # Incrementar um dia
        time.sleep(3)
    else:
        print('Tipo de data desconhecido.')
        