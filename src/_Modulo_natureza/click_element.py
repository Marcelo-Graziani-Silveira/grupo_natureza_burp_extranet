import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Função auxiliar para clicar em um elemento com tentativas e WebDriverWait
def click_element(driver, xpath, max_attempts=5):
    for attempt in range(max_attempts):
        try:
            element = WebDriverWait(driver, 15).until(EC.element_to_be_clickable((By.XPATH, xpath)))
            element.click()
            return True
        except Exception as e:
            print(f"Tentativa {attempt + 1} falhou: {e}")
            time.sleep(15)
    print("Quantidade de tentativas excedida para clique no elemento")
    return False
    
