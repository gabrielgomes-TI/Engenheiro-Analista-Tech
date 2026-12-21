<div align="center">

# 💳 Análise de Inadimplência de Crédito

### Engenharia de dados do zero, feita inteiramente em um celular 📱

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL_Avançado-CC2927?style=for-the-badge&logo=databricks&logoColor=white)
![Looker Studio](https://img.shields.io/badge/Looker_Studio-4285F4?style=for-the-badge&logo=looker&logoColor=white)
![Termux](https://img.shields.io/badge/Termux-000000?style=for-the-badge&logo=termux&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

<img src="https://skillicons.dev/icons?i=postgres,python,git,github,linux&perline=5" alt="Tecnologias" />

[![Abrir dashboard](https://img.shields.io/badge/📊_Abrir_dashboard-Looker_Studio-4285F4?style=for-the-badge)](https://datastudio.google.com/reporting/b3bb7682-2aea-4b9d-8d20-e6b835d5289b)

</div>

---

## 📌 Sobre o projeto

Neste projeto eu construí um **banco de dados de crédito do zero**, analisei a **inadimplência por faixa de renda** com SQL avançado e publiquei um **dashboard online**.

Tudo foi feito pelo **celular**: o PostgreSQL roda no **Termux**, e os dados fictícios foram gerados com **Python (Faker)** no **Pydroid**.

> ⚠️ **Os dados são 100% fictícios**, gerados com a biblioteca Faker. O padrão observado nos resultados depende de como os dados foram gerados.

---

## 🛠️ Tecnologias

| Tecnologia | Uso no projeto |
|---|---|
| 🐘 **PostgreSQL** | Banco de dados relacional (rodando no Termux) |
| 🐍 **Python + Faker** | Geração de 500 clientes, 538 contratos e 4.234 parcelas fictícias |
| 🧠 **SQL avançado** | CTE, VIEW, Window Functions, FILTER, CASE, índices |
| 📊 **Looker Studio** | Dashboard online com os indicadores |
| 📱 **Termux / Pydroid** | Ambiente de desenvolvimento no celular |
| 🐙 **Git / GitHub** | Versionamento e portfólio |

---

## 🗄️ Estrutura do banco

```
clientes (1) ───< contratos (N) ───< parcelas (N)
```

| Tabela | Registros | Colunas |
|---|---|---|
| `clientes` | 500 | id_cliente, nome, cidade, renda_mensal, status |
| `contratos` | 538 | id_contrato, id_cliente, valor_total, n_parcelas, data_contrato |
| `parcelas` | 4.234 | id_parcela, id_contrato, numero, valor, vencimento, data_pagamento, dias_atraso |

---

## 📈 Resultado: inadimplência por faixa de renda

**Critério:** parcela com **mais de 30 dias de atraso**.

| Faixa de renda | Parcelas | Inadimplentes | % Inadimplência |
|---|---:|---:|---:|
| Até 2 mil | 148 | 28 | **18,92%** |
| 2 a 5 mil | 1.032 | 124 | **12,02%** |
| 5 a 10 mil | 2.150 | 130 | **6,05%** |
| Acima de 10 mil | 904 | 57 | **6,31%** |

**Leitura:** a inadimplência diminui conforme a renda aumenta e se estabiliza em torno de 6% a partir de 5 mil. A faixa "até 2 mil" tem poucas parcelas (148), então o percentual dela é menos confiável.

---

## 📊 Dashboard (Looker Studio)

Dashboard interativo com a inadimplência por faixa de renda, alimentado pelos dados exportados do PostgreSQL.

[![Abrir dashboard](https://img.shields.io/badge/Abrir_dashboard-Looker_Studio-4285F4?style=for-the-badge&logo=looker&logoColor=white)](https://datastudio.google.com/reporting/b3bb7682-2aea-4b9d-8d20-e6b835d5289b)

**Como foi construído:** PostgreSQL → `\copy` para CSV → upload no Looker Studio, com campos calculados (`inadimplentes` e `pct_inadimplencia`) usando `CASE WHEN dias_atraso > 30`.

**Exportação dos dados (psql):**

```sql
\copy (
  SELECT c.id_cliente, c.cidade, c.renda_mensal,
    CASE
      WHEN c.renda_mensal < 2000 THEN '1. Até 2 mil'
      WHEN c.renda_mensal < 5000 THEN '2. 2 a 5 mil'
      WHEN c.renda_mensal < 10000 THEN '3. 5 a 10 mil'
      ELSE '4. Acima de 10 mil'
    END AS faixa_renda,
    ct.id_contrato, p.numero, p.valor, p.vencimento, p.dias_atraso,
    (p.dias_atraso > 30) AS inadimplente
  FROM clientes c
  JOIN contratos ct ON ct.id_cliente = c.id_cliente
  JOIN parcelas p ON p.id_contrato = ct.id_contrato
) TO 'parcelas_dashboard.csv' CSV HEADER
```

---

## 🔭 VIEW: o que é e por que usei

Uma **VIEW** é uma **consulta salva com um nome**. Ela **não guarda dados**: guarda apenas o `SELECT`. Toda vez que alguém consulta a view, o banco executa a consulta de novo e devolve os dados atualizados.

### Por que usar VIEW?

- ✅ **Evita repetir código grande:** em vez de colar 20 linhas, basta um `SELECT * FROM vw_...`
- ✅ **Centraliza a regra de negócio:** se o critério de inadimplência mudar (de 30 para 60 dias), altero em **um lugar só**
- ✅ **Facilita o dashboard:** a ferramenta de BI lê a view como se fosse uma tabela
- ✅ **Organiza o banco:** esconde a complexidade dos JOINs

### A view deste projeto

```sql
CREATE VIEW vw_inadimplencia_renda AS
WITH base AS (
  SELECT
    CASE
      WHEN c.renda_mensal < 2000 THEN '1. Até 2 mil'
      WHEN c.renda_mensal < 5000 THEN '2. 2 a 5 mil'
      WHEN c.renda_mensal < 10000 THEN '3. 5 a 10 mil'
      ELSE '4. Acima de 10 mil'
    END AS faixa_renda,
    p.dias_atraso
  FROM clientes c
  JOIN contratos ct ON ct.id_cliente = c.id_cliente
  JOIN parcelas p ON p.id_contrato = ct.id_contrato
)
SELECT
  faixa_renda,
  COUNT(*) AS total_parcelas,
  COUNT(*) FILTER (WHERE dias_atraso > 30) AS inadimplentes,
  ROUND(100.0 * COUNT(*) FILTER (WHERE dias_atraso > 30) / COUNT(*), 2) AS pct_inadimplencia
FROM base
GROUP BY faixa_renda;
```

### Como usar

```sql
SELECT * FROM vw_inadimplencia_renda ORDER BY faixa_renda;
```

### Comandos úteis de VIEW

| Comando | O que faz |
|---|---|
| `CREATE VIEW nome AS ...` | cria a view |
| `CREATE OR REPLACE VIEW nome AS ...` | altera a consulta sem apagar a view |
| `DROP VIEW nome;` | apaga a view |
| `\dv` | lista as views no `psql` |

### VIEW vs Materialized View

| | **VIEW** | **MATERIALIZED VIEW** |
|---|---|---|
| Guarda dados? | ❌ Não | ✅ Sim (resultado pronto) |
| Atualizada? | Sempre, a cada consulta | Só com `REFRESH` |
| Velocidade | Roda a consulta toda vez | Mais rápida |
| Quando usar | Dados sempre atuais | Relatórios pesados |

```sql
CREATE MATERIALIZED VIEW mv_inadimplencia_renda AS
SELECT * FROM vw_inadimplencia_renda;

REFRESH MATERIALIZED VIEW mv_inadimplencia_renda;
```

---

## 🚀 SQL avançado usado e estudado no projeto

### 1. CTE (Common Table Expression)

Uma "tabela temporária" criada com `WITH`, que existe só durante a consulta. Deixa o código mais legível do que subconsultas aninhadas. Na view acima, `base` é uma CTE.

### 2. `FILTER` e `CASE`

- `COUNT(*) FILTER (WHERE condição)` conta apenas as linhas que atendem à condição (recurso do PostgreSQL).
- `CASE WHEN ... THEN ... ELSE ... END` é o "if" do SQL, usado aqui para criar as faixas de renda.

### 3. Window Functions

Fazem cálculos sobre um conjunto de linhas **sem agrupar** (diferente do `GROUP BY`, que colapsa as linhas).

| Função | O que faz |
|---|---|
| `ROW_NUMBER()` | numera as linhas (1, 2, 3...) sem repetir |
| `RANK()` | ranking com empates, pulando posições (1, 1, 3) |
| `DENSE_RANK()` | ranking com empates, sem pular (1, 1, 2) |
| `LAG()` / `LEAD()` | valor da linha anterior / seguinte |
| `SUM() OVER` | soma acumulada ou por grupo |

**Ranking de inadimplência por cidade:**

```sql
WITH por_cidade AS (
  SELECT
    c.cidade,
    COUNT(*) AS total_parcelas,
    COUNT(*) FILTER (WHERE p.dias_atraso > 30) AS inadimplentes
  FROM clientes c
  JOIN contratos ct ON ct.id_cliente = c.id_cliente
  JOIN parcelas p ON p.id_contrato = ct.id_contrato
  GROUP BY c.cidade
)
SELECT
  cidade,
  total_parcelas,
  inadimplentes,
  ROUND(100.0 * inadimplentes / total_parcelas, 2) AS pct_inadimplencia,
  RANK() OVER (ORDER BY inadimplentes::numeric / total_parcelas DESC) AS ranking
FROM por_cidade;
```

**Valor acumulado pago por cliente:**

```sql
SELECT
  ct.id_cliente,
  p.vencimento,
  p.valor,
  SUM(p.valor) OVER (
    PARTITION BY ct.id_cliente
    ORDER BY p.vencimento
  ) AS acumulado
FROM parcelas p
JOIN contratos ct ON ct.id_contrato = p.id_contrato;
```

**Comparar com a parcela anterior (`LAG`):**

```sql
SELECT
  id_contrato,
  numero,
  dias_atraso,
  LAG(dias_atraso) OVER (PARTITION BY id_contrato ORDER BY numero) AS atraso_parcela_anterior
FROM parcelas;
```

### 4. Performance: índices e `EXPLAIN ANALYZE`

```sql
CREATE INDEX idx_parcelas_contrato ON parcelas (id_contrato);
CREATE INDEX idx_contratos_cliente ON contratos (id_cliente);

EXPLAIN ANALYZE
SELECT * FROM vw_inadimplencia_renda;
```

- **Índice:** acelera buscas e JOINs em colunas muito usadas.
- **`EXPLAIN ANALYZE`:** mostra como o banco executou a consulta e onde ela está lenta.

### 5. Outros conceitos

| Conceito | Resumo |
|---|---|
| `WHERE` vs `HAVING` | `WHERE` filtra antes de agrupar, `HAVING` filtra depois |
| `INNER` / `LEFT` JOIN | só o que casa nos dois lados / tudo da esquerda + o que casar |
| `COALESCE(x, 0)` | troca `NULL` por um valor |
| `UNION` vs `UNION ALL` | `ALL` não remove duplicados e é mais rápido |
| Transações (ACID) | `BEGIN`, `COMMIT`, `ROLLBACK` |

---

## ▶️ Como reproduzir

1. Instale o PostgreSQL no Termux e crie o banco: `CREATE DATABASE projeto_dados;`
2. Crie as tabelas `clientes`, `contratos` e `parcelas`
3. Rode `gera_clientes.py` e `gera_contratos.py` para popular o banco
4. Execute o SQL da view e as consultas da pasta `consultas/`
5. Teste: `SELECT * FROM vw_inadimplencia_renda;`
6. Exporte o CSV com o comando `\copy` da seção do dashboard e suba no Looker Studio

---

## 🎯 O que aprendi

- Modelar um banco relacional com chaves estrangeiras
- Gerar dados fictícios realistas com Python
- Escrever consultas com CTE, CASE, FILTER e VIEW
- Entender Window Functions, índices e performance
- Fazer um ETL manual: PostgreSQL → CSV → dashboard no Looker Studio
- Construir um projeto completo de dados usando só um celular

---

## 👨‍💻 Autor

**Gabriel Gomes da Silva**
Estudante de Gestão da Tecnologia da informação de análise e engenharia de dados 
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/gabriel-gomes-da-silva-442b41400)
