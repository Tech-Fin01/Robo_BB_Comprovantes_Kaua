import os
import base64
import time
import subprocess
import tkinter as tk

import logging
from unicodedata import normalize
from locale import normalize

import pandas as pd
import re


from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.print_page_options import PrintOptions
from selenium.webdriver import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium import webdriver
from selenium.webdriver.common.by import By


from src.paste import CAMINHO_PLANILHA
root = tk.Tk()
root.withdraw()



def send_element (driver, xpath, texto=None,tentativas=5, espera=20):

    contador = 0
    while contador < tentativas:
        try:
            element = WebDriverWait(driver, espera).until(
                EC.presence_of_element_located((By.XPATH, xpath))
            )
            element.click()
            element.send_keys(Keys.CONTROL + "a")


            print("Clique realizado com sucesso")

            if texto:
                element.send_keys(texto)
                print("Texto enviado com sucesso")

            return True

        except TimeoutException:
            print("Tentativa falhou: elemento não apareceu no tempo limite.")

        except NoSuchElementException:
            print("Tentativa falhou: elemento não encontrado.")

        except ElementClickInterceptedException:
            print("Tentativa falhou: clique bloqueado por outro elemento.")
        except Exception as e:
            print(f"Tentativa falhou com erro inesperado: {e}")

        contador +=1
        time.sleep(2)

    raise  Exception(f"Erro: não foi possível interagir com o elemento {xpath} após {tentativas} tentativas.")




def valor_custa (texto):
    if texto is None:
        return None
    s = str(texto)
    s = s.replace('R$', '').strip()
    s = s.replace('.', '')
    s = s.replace(',', '.')
    s = re.sub(r'[^\d\.]', '', s)
    try:
        return float(s)
    except ValueError:
        return None


def status_npj (texto):
    if texto is None:
        return ''
    t = normalize('NFKD', texto).encode('ASCII', 'ignore').decode('ASCII')
    return t.strip().lower()

STATUS_PERMITIDOS = {'Efetivado/liquidado'}

def normalizar_valor(texto):
    # Remove R$, pontos de milhar e troca vírgula por ponto
    return texto.replace("R$", "").replace(".", "").replace(",", ".").strip()


def carregar_excel(base_dir):
    base_dir = r'plan'
    os.chdir(base_dir)
    cam = os.path.join(base_dir, CAMINHO_PLANILHA, "*.xlsx")






def salvar_parcial(df, base_dir, CAMINHO_PLANILHA):
    parcial_cam = os.path.join(base_dir, CAMINHO_PLANILHA, "teste_status_parcial.xlsx")
    df.to_excel(parcial_cam, index=False)
    print("Planilha parcial salva:", parcial_cam)


import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, ElementNotInteractableException

def clicar_com_tentativas(driver, locator, by=By.XPATH, tentativas=3, timeout=10):
    for tentativa in range(tentativas):
        try:
            element = WebDriverWait(driver, timeout).until(
                EC.element_to_be_clickable((by, locator))
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(1)
            element.click()
            print(f"✅ Clique realizado na tentativa {tentativa+1}")
            return True
        except (TimeoutException, ElementNotInteractableException) as e:
            print(f"⚠️ Tentativa {tentativa+1} falhou: {e}")
            time.sleep(2)
    print("❌ Não foi possível clicar no elemento após várias tentativas.")
    return False