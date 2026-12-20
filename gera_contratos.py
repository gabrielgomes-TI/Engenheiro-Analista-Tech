import random
from datetime import date, timedelta
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+pg8000://u0_a246@localhost:5432/projeto_dados"
)
random.seed(42)
HOJE = date(2026, 12, 19)

clientes = pd.read_sql(
    "SELECT id_cliente, renda_mensal FROM clientes", engine
)

contratos, parcelas = [], []
id_contrato, id_parcela = 1, 1

for _, c in clientes.iterrows():
    if random.random() > 0.7:
        continue  # cerca de 70% dos clientes têm crédito
    renda = float(c["renda_mensal"])
    for _ in range(random.randint(1, 2)):
        n = random.choice([3, 6, 10, 12])
        total = round(random.uniform(300, 5000), 2)
        valor_parc = round(total / n, 2)
        data_ct = date(2025, 1, 1) + timedelta(days=random.randint(0, 600))
        contratos.append({
            "id_contrato": id_contrato,
            "id_cliente": int(c["id_cliente"]),
            "valor_total": total,
            "n_parcelas": n,
            "data_contrato": data_ct,
        })
        # regra: quanto maior a parcela em relação à renda, maior o risco
        prob_atraso = min(0.05 + (valor_parc / renda) * 2, 0.6)
        for k in range(1, n + 1):
            venc = data_ct + timedelta(days=30 * k)
            pago, atraso = None, 0
            if venc <= HOJE:
                if random.random() < prob_atraso:
                    dias = random.randint(1, 45)
                    if random.random() < 0.3 or venc + timedelta(days=dias) > HOJE:
                        atraso = (HOJE - venc).days  # em aberto
                    else:
                        atraso = dias
                        pago = venc + timedelta(days=dias)
                else:
                    pago = venc
            parcelas.append({
                "id_parcela": id_parcela,
                "id_contrato": id_contrato,
                "numero": k,
                "valor": valor_parc,
                "vencimento": venc,
                "data_pagamento": pago,
                "dias_atraso": atraso,
            })
            id_parcela += 1
        id_contrato += 1

pd.DataFrame(contratos).to_sql("contratos", engine, if_exists="append", index=False)
pd.DataFrame(parcelas).to_sql("parcelas", engine, if_exists="append", index=False)
print(len(contratos), "contratos e", len(parcelas), "parcelas carregados")
