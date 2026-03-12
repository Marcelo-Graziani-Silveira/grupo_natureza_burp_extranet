import time
from selenium.webdriver.common.by import By

def remove(driver, xpath, qtd_tentativas=5):
    """Removo um elemento html contido em um determinado xpath

    Args:
        driver (Webdriver): webdriver em execucao
        xpath (str): xpath do elemento que sera removido
        qtd_tentativas (int, optional): quantidade de tentativas para remover o elemento. Defaults to 5.
    """
    for i in range(qtd_tentativas):
        try:
            element = driver.find_element(By.XPATH, xpath)
            driver.execute_script("arguments[0].parentNode.removeChild(arguments[0]);", element)
            break
        except Exception as e:
            print(e)
        time.sleep(1)
    