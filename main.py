import base64

import sys
import os
import time
import subprocess
import tkinter as tk
#ok



import pandas as pd

from src.paste import CAMINHO_COMPROVANTE, CAMINHO_PLANILHA
from src.config import send_element, STATUS_PERMITIDOS, valor_custa, clicar_com_tentativas

#------------------selenium------------------------------

from selenium.webdriver.common.print_page_options import PrintOptions
from selenium.webdriver import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium import webdriver
from selenium.webdriver.common.by import By

root = tk.Tk()
root.withdraw()


base_dir = r'C:\Users\samuelnogueira\PycharmProjects\PythonProject\Robo_BB_comprovantes\plan'
os.chdir(base_dir)

def salvar_parcial(df):
    parcial_cam = os.path.join(base_dir, CAMINHO_PLANILHA, "teste_status_parcial.xlsx")
    df.to_excel(parcial_cam, index=False)
    print("Planilha parcial salva:", parcial_cam)


#---------------abrir chrome-------------------------------------

# ------------------subprocess -----------------------------------
subprocess.Popen([
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "--remote-debugging-port=9222",
    "--user-data-dir=C:\\ChromeDebugTemp"
])

#---------------------------------------------------------------------------------------

# Instrução para abrir o Chrome manualmente
print("Abra o Chrome com o comando abaixo e faça login se necessário:")
#Abre servidor

options = Options()
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
# Remove a flag "webdriver" que sites usam para detectar automação
options.add_argument("--disable-blink-features=AutomationControlled")
# Define um User-Agent comum (simula um navegador normal)
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                     "AppleWebKit/537.36 (KHTML, like Gecko) "
                     "Chrome/114.0.0.0 Safari/537.36")
# driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")
input("Depois de abrir o Chrome, pressione ENTER para continuar...")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")
print("Conectando ao Chrome existente (modo debug)...")
# driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


#-------entrando no frame de busca--------------------------------------------------------------------

cam = os.path.join(base_dir, CAMINHO_PLANILHA, "teste.xlsx")
df = pd.read_excel(cam)

df["status"] = ""

for linha, coluna in df.iterrows():
    npj = str(coluna["NPJ"]).strip()  # NPJ - PLANILHA
    valor = coluna["Valor da Custa"]  # VALOR DA CUSTA - PLANILHA
    id_doc = coluna["ID Custa"]  # ID DE CUSTA - PLANILHA

    # entra no condicional
    try:
        driver.switch_to.default_content()  # verifica a existencia de pagina e a atribui
        frame_p = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="WIDGET_ID_1"]'))
        )  # frame
        driver.switch_to.frame(frame_p)  # entra no frame

        # input(npj)
        # abaixo verfica se a informação no campo de pesquisa npj e exclui
        try:
            element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH,
                                                '//*[@id="custos-page"]/body/plt-template-base/div/ng-transclude/ng-view/div/div/section/article/div/div/div/div/div[1]/ng-include/section/article/form/div[2]/div/input-processo/div/label/span[2]/span'))
            )
            # # element = driver.find_element(By.CLASS_NAME, "mi mi--close clear-input ng-scope")
            # element = driver.find_element(By.XPATH, '//*[@id="custos-page"]/body/plt-template-base/div/ng-transclude/ng-view/div/div/section/article/div/div/div/div/div[1]/ng-include/section/article/form/div[2]/div/input-processo/div/label/span[2]/span')
            element.click()
            time.sleep(1)
        except:
            pass

        try:
            send_element(driver, '//*[@id="npj"]', texto=npj)  # pega informação do npj conforme planilha
            time.sleep(2)
        except Exception as e:
            print("atribuindo informação a planilha")
            df.at[linha, "status"] = "não encontrado"
            salvar_parcial(df)
            continue

        # rola um pouco pra baixo - adaptar
        # driver.execute_script("window.scrollBy(0, 500);")

        # entra no frame de casos
        frame_article = driver.find_elements(By.XPATH, '//*[@id="custos-page"]//table/tbody')

        caso_ok = False
        cont = set()

        # laço para entrar na lista
        for elem in frame_article:

            # pega lista de planilha (informações)
            # input("test1")
            colunas = elem.find_elements(By.TAG_NAME, "tr")  # pega informações da lista
            # input("test2")
            # cria variaveis
            text_valor, text_status = None, None

            # laço para verificar colunas
            for idx, col in enumerate(colunas, start=1):
                info = col.find_elements(By.TAG_NAME, "td")
                if len(info) < 7:
                    continue

                text_valor = info[6].text.strip()
                text_status = info[4].text.strip().capitalize()

                valor_extraido = valor_custa(text_valor)

                print(f"Linha {idx} -> Valor: {text_valor} | Status: {text_status}")

                if valor_extraido == float(valor) and text_status.strip().capitalize() in STATUS_PERMITIDOS:
                    print(f"Valor: {text_valor} | Status: {text_status} | encontrado na linha")
                    copy = (text_valor, text_status)

                    if copy not in cont:
                        print(f"✅ Encontrado na linha {idx}: {copy}")
                        cont.add(copy)
                        caso_ok = True

                        # print(f'teste paginas {driver.window_handles}')

                        try:
                            botao = col.find_element(By.TAG_NAME, "button")
                            botao.click()
                            print(f"🔘 Clique realizado na linha {idx}")
                        except Exception as e:
                            print(f"Erro ao clicar no botão na linha {idx}: {e}")

                        # driver.execute_script("window.scrollBy(0, document.body.scrollHeight);")
                        #
                        # time.sleep(2)


                        # print(f'teste paginas2 {driver.window_handles}')

                        # element = WebDriverWait(driver, 20).until(
                        #     EC.presence_of_element_located((By.XPATH, "//div[contains(@aria-label,'Comprovantes')]"))
                        # )
                        # element.click()

                        clicar_com_tentativas(driver,"//div[contains(@aria-label,'Comprovantes')]", By.XPATH,tentativas=3, timeout=20)

                        time.sleep(2)

                        clicar_com_tentativas(driver,"a.btn--link.p-n[name='itensComprov']", By.CSS_SELECTOR,tentativas=3, timeout=15)
                        time.sleep(3)

                        # clica no icone para visualizar
                        # element = WebDriverWait(driver, 15).until(
                        #     EC.presence_of_element_located((By.CSS_SELECTOR, "a.btn--link.p-n[name='itensComprov']"))
                        # )

                        # element.click()




                        # verifica quantas telas á na automação
                        handles = driver.window_handles
                        # print(f'teste paginas3 {driver.window_handles}')
                        # vai para a tela de comprovante
                        try:
                            driver.switch_to.window(driver.window_handles[-1])
                        except IndexError:
                            print("Nenhuma janela de comprovante encontrado")



                        # Configurar opções de impressão
                        print_options = PrintOptions()

                        print_options.orientation = "landscape"  # Orientação: 'portrait' ou 'landscape'
                        # Função para imprimir

                        pdf_base64 = driver.print_page(print_options=print_options)
                        # passa o caminho de pasta para salvar arquivo, como nome ja pronto

                        directory = os.path.join(CAMINHO_COMPROVANTE, f"{id_doc}.pdf")
                        # Salvar o conteúdo como PDF

                        with open(directory, "wb") as f:
                            f.write(base64.b64decode(pdf_base64))

                        print("DOCUMENTO FOI SALVO", directory)
                        df.at[linha, "status"] = "ok"

                        time.sleep(1)

                        salvar_parcial(df)
                        # fecha pagina de comprovantes
                        handles = driver.current_window_handle
                        driver.close()
                        # input("test3")
                        time.sleep(2)
                        # volta a pagina principal
                        # print(driver.window_handles)
                        # print(driver.window_handles[0])
                        driver.switch_to.window(driver.window_handles[1])

                        # input("test4")
                        # print(driver.current_url)

                        time.sleep(1)
                        driver.back()




                    else:
                        print(f"⚠️ Duplicidade detectada na linha {idx}: {copy}")
                else:
                    print("Célula diferente, indo para próxima linha...")

        if not caso_ok:
            print(f"Nenhum pagamento válido encontrado para NPJ {npj}. Pulando para o próximo...")
            df.at[linha, "status"] = "sem pagamentos"
            salvar_parcial(df)
            continue

        # clica em comprovantes

        # volta uma pagina
    except Exception as e:
        print(f"Erro ao processar NPJ {npj}: {e}")
        driver.switch_to.frame(frame_p)
        time.sleep(2)
        send_element(driver, '//*[@id="npj"]', texto=npj)
        time.sleep(2)

        continue

novo_cam = os.path.join(base_dir, CAMINHO_PLANILHA, "teste_status.xlsx")
print("gerado nova planilha status ", [novo_cam])
df.to_excel(novo_cam, index=False)

driver.quit()
