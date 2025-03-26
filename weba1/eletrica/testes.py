import pandas as pd

dados = [
    ["Ana", 25, "São Paulo"],
    ["Bruno", 30, "Rio de Janeiro"],
    ["Carlos", 35, "Belo Horizonte"]
]

colunas = ["tes", "Idade", "Cidade"]

df = pd.DataFrame(dados, columns=colunas)
print(df)