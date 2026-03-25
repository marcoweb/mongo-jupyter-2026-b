from pymongo import MongoClient
import pandas as pd
from datetime import datetime
import random

client = MongoClient("mongodb://localhost:27017/")
db = client["clinica_veterinaria"]
colecao = db["atendimentos"]

colecao.delete_many({})

cidades = ["Assis", "Ourinhos", "Pompeia", "Marília"]
servicos = ["Consulta", "Vacina", "Cirurgia", "Banho"]
pagamentos = ["Dinheiro", "Cartão", "Pix"]

dados = []

for i in range(50):
    dados.append({
        "tutor": f"Tutor {i}",
        "animal": random.choice(["Cachorro", "Gato"]),
        "servico": random.choice(servicos),
        "valor": round(random.uniform(50, 300), 2),
        "cidade": random.choice(cidades),
        "data": datetime.now(),
        "forma_pagamento": random.choice(pagamentos)
    })

colecao.insert_many(dados)

consulta_valor = list(colecao.find({
    "valor": {"$gte": 90, "$lte": 200}
}))

consulta_cidades = list(colecao.find({
    "cidade": {"$in": cidades}
}))

df = pd.DataFrame(consulta_cidades)

faturamento_total = float(df["valor"].sum())
faturamento_por_cidade = df.groupby("cidade")["valor"].sum().to_dict()
faturamento_por_servico = df.groupby("servico")["valor"].sum().to_dict()
ticket_medio_geral = float(df["valor"].mean())
ticket_medio_por_cidade = df.groupby("cidade")["valor"].mean().to_dict()
servico_mais_lucrativo = max(faturamento_por_servico, key=faturamento_por_servico.get)
cidade_maior_faturamento = max(faturamento_por_cidade, key=faturamento_por_cidade.get)

top_3 = df.sort_values(by="valor", ascending=False).head(3)
top_3_atendimentos = top_3.to_dict(orient="records")

relatorio = {
    "data_geracao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "faturamento_total": faturamento_total,
    "faturamento_por_cidade": faturamento_por_cidade,
    "faturamento_por_servico": faturamento_por_servico,
    "ticket_medio_geral": ticket_medio_geral,
    "ticket_medio_por_cidade": ticket_medio_por_cidade,
    "servico_mais_lucrativo": servico_mais_lucrativo,
    "cidade_maior_faturamento": cidade_maior_faturamento,
    "top_3_atendimentos": top_3_atendimentos
}

db["relatorios"].insert_one(relatorio)

print(relatorio)
