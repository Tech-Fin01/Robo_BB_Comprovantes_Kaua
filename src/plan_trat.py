import os
import time
import pandas as pd

base_dir = r'..\plan'
os.chdir(base_dir)

caminho = os.path.join(base_dir, f"{base_dir}/teste.xlsx")

#carregar planilha

df = pd.read_excel(caminho)
# Mostrar as primeiras linhas
print(df.head())

for linha, valor in df.iterrows():
    print( str(valor["ID Custa"]) + " + " + valor["NPJ"])

