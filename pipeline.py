import random
import pandas as pd
from faker import Faker
from sqlalchemy import create_engine

USUARIO = "u0_a246" # troque pelo resultado do whoami
engine = create_engine(
    f"postgresql+pg8000://{USUARIO}@localhost:5432/projeto_dados"
)

fake = Faker("pt_BR")
Faker.seed(42)
random.seed(42)

linhas = []
for i in range(1, 501):
    linhas.append({
        "id_cliente": i,
        "nome": fake.name(),
        "cidade": fake.city(),
        "renda_mensal": round(random.uniform(1500, 12000), 2),
        "status": random.choice(["ativo", "inativo"]),
    })

df = pd.DataFrame(linhas)
df.to_sql("clientes", engine, if_exists="append", index=False)
print(len(df), "clientes carregados")
