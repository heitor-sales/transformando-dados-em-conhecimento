import pandas as pd
import re
import matplotlib.pyplot as plt

# -----------------------------
# Ler CSVs
# -----------------------------
vendas = pd.read_csv("Vendas Globais.csv", sep=",")
fornecedores = pd.read_csv("Fornecedores.csv", sep=",")
transportadoras = pd.read_csv("Transportadoras.csv", sep=",")
vendedores = pd.read_csv("Vendedores.csv", sep=",")

# -----------------------------
# Converter datas
# -----------------------------
vendas["Data"] = pd.to_datetime(vendas["Data"], errors="coerce", dayfirst=True)
vendas["Ano"] = vendas["Data"].dt.year

# =====================================================
# PERGUNTAS + GRÁFICOS
# =====================================================

# -----------------------------
# Pergunta 1: 10 maiores clientes ($)
# -----------------------------
top_clientes = (
    vendas.groupby(["ClienteID","ClienteNome"])["Vendas"]
    .sum().reset_index().sort_values("Vendas", ascending=False).head(10)
)
print("Pergunta 1 - Top 10 clientes:")
print(top_clientes)

if not top_clientes.empty:
    top_clientes.plot(kind="barh", x="ClienteNome", y="Vendas", legend=False, figsize=(10,6), color="skyblue")
    plt.title("Top 10 Clientes - Vendas ($)")
    plt.xlabel("Vendas ($)")
    plt.ylabel("Cliente")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

# -----------------------------
# Pergunta 2: 3 maiores países ($)
# -----------------------------
top_paises = (
    vendas.groupby("ClientePaís")["Vendas"]
    .sum().reset_index().sort_values("Vendas", ascending=False).head(3)
)
print("\nPergunta 2 - Top 3 países:")
print(top_paises)

if not top_paises.empty:
    top_paises.plot(kind="bar", x="ClientePaís", y="Vendas", legend=False, figsize=(8,5), color="orange")
    plt.title("Top 3 Países - Vendas ($)")
    plt.ylabel("Vendas ($)")
    plt.tight_layout()
    plt.show()

# -----------------------------
# Pergunta 3: Categorias que geram maior faturamento no Brasil
# -----------------------------
brasil = vendas[vendas["ClientePaís"].str.lower().str.contains("brazil|brasil", na=False)]
top_categorias_brasil = (
    brasil.groupby("CategoriaNome")["Vendas"]
    .sum().reset_index().sort_values("Vendas", ascending=False)
)
print("\nPergunta 3 - Categorias Brasil:")
print(top_categorias_brasil)

if not top_categorias_brasil.empty:
    top_categorias_brasil.plot(kind="barh", x="CategoriaNome", y="Vendas", legend=False, figsize=(10,6), color="green")
    plt.title("Categorias - Brasil")
    plt.xlabel("Vendas ($)")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

# -----------------------------
# Pergunta 4: Despesa com frete por transportadora
# -----------------------------
frete_transportadora = (
    vendas.groupby("TransportadoraID")["Frete"].sum().reset_index().sort_values("Frete", ascending=False)
    .merge(transportadoras, on="TransportadoraID", how="left")
)
print("\nPergunta 4 - Frete por transportadora:")
print(frete_transportadora)

if not frete_transportadora.empty:
    frete_transportadora.plot(kind="bar", x="TransportadoraNome", y="Frete", legend=False, figsize=(10,5), color="purple")
    plt.title("Frete por Transportadora")
    plt.ylabel("Frete ($)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()

# -----------------------------
# Pergunta 5: Principais clientes 'Men’s Footwear' na Alemanha
# -----------------------------
mask_mens = vendas["CategoriaNome"].str.contains(
    r"\bmen\b|\bmens\b|footwear|calçados masculinos|calcados masculinos|men['´’]s footwear",
    na=False, case=False
)
mens_alemanha = vendas[mask_mens & vendas["ClientePaís"].str.lower().str.contains("germany|alemanha", na=False)]
top_clientes_mens_alem = (
    mens_alemanha.groupby(["ClienteID","ClienteNome"])["Vendas"]
    .sum().reset_index().sort_values("Vendas", ascending=False).head(10)
)
print("\nPergunta 5 - Principais clientes Men’s Footwear Alemanha:")
print(top_clientes_mens_alem)

if not top_clientes_mens_alem.empty:
    top_clientes_mens_alem.plot(kind="barh", x="ClienteNome", y="Vendas", legend=False, figsize=(10,6), color="red")
    plt.title("Top Clientes Men’s Footwear - Alemanha")
    plt.xlabel("Vendas ($)")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

# -----------------------------
# Pergunta 6: Vendedores que mais dão desconto nos EUA
# -----------------------------
eua = vendas[vendas["ClientePaís"].str.lower().str.contains("united states|usa|eua", na=False)]
desconto_vendedores = (
    eua.groupby(["VendedorID"])["Desconto"].sum().reset_index().sort_values("Desconto", ascending=False)
    .merge(vendedores, on="VendedorID", how="left")
)
print("\nPergunta 6 - Vendedores que mais dão desconto EUA:")
print(desconto_vendedores.head(10))

if not desconto_vendedores.empty:
    desconto_vendedores.head(10).plot(kind="bar", x="VendedorNome", y="Desconto", legend=False, figsize=(10,5), color="brown")
    plt.title("Vendedores que Mais Dão Desconto - EUA")
    plt.ylabel("Desconto ($)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()

# -----------------------------
# Pergunta 7: Fornecedores que dão maior margem 'Womens Wear'
# -----------------------------
mask_womens = vendas["CategoriaNome"].str.lower().str.contains("women|womens|vestuário feminino|vestuario feminino", na=False)
womens = vendas[mask_womens].copy()
if "Margem Bruta" in womens.columns and womens["Margem Bruta"].notna().any():
    womens["_margem$_"] = womens["Margem Bruta"].fillna(0.0)
else:
    womens["_margem$_"] = womens["Vendas"] - womens["Vendas Custo"]
margem_fornecedores = (
    womens.groupby("FornecedorID")["_margem$_"].sum().reset_index().sort_values("_margem$_", ascending=False)
    .merge(fornecedores, on="FornecedorID", how="left")
)
print("\nPergunta 7 - Fornecedores maior margem Womens Wear:")
print(margem_fornecedores.head(10))

if not margem_fornecedores.empty:
    margem_fornecedores.head(10).plot(kind="bar", x="FornecedorNome", y="_margem$_", legend=False, figsize=(10,5), color="pink")
    plt.title("Fornecedores - Maior Margem Womens Wear")
    plt.ylabel("Margem ($)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()

# -----------------------------
# Pergunta 8: Vendas 2009-2012 e tendência
# -----------------------------
anos = [2009,2010,2011,2012]
vendas_anos = vendas[vendas["Ano"].isin(anos)].groupby("Ano")["Vendas"].sum().reset_index().sort_values("Ano")
print("\nPergunta 8 - Vendas 2009-2012:")
print(vendas_anos)
diffs = vendas_anos["Vendas"].diff().dropna()
if (diffs > 0).all():
    tendencia = "Crescendo"
elif (diffs < 0).all():
    tendencia = "Decaindo"
else:
    tendencia = "Estável/misto"
print("Tendência do faturamento:", tendencia)

if not vendas_anos.empty:
    vendas_anos.plot(kind="line", x="Ano", y="Vendas", marker="o", figsize=(8,5), color="blue")
    plt.title("Vendas 2009-2012")
    plt.ylabel("Vendas ($)")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# -----------------------------
# Pergunta 9: Clientes Men’s Footwear 2013 por cidade
# -----------------------------
mens_2013 = vendas[mask_mens & (vendas["Ano"]==2013)]
clientes_cidades = (
    mens_2013.groupby(["ClienteID","ClienteNome","ClienteCidade"])["Vendas"]
    .sum().reset_index().sort_values("Vendas", ascending=False)
)
print("\nPergunta 9 - Clientes Men’s Footwear 2013 por cidade:")
print(clientes_cidades.head(20))

if not clientes_cidades.empty:
    clientes_cidades.head(10).plot(kind="bar", x="ClienteCidade", y="Vendas", legend=False, figsize=(10,5), color="cyan")
    plt.title("Clientes Men’s Footwear 2013 por Cidade")
    plt.ylabel("Vendas ($)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()
else:
    print("⚠️ Nenhum dado encontrado para Pergunta 9.")

# -----------------------------
# Pergunta 10: Vendas Europa por país
# -----------------------------
EU_COUNTRIES = [
    "germany","france","spain","italy","uk","united kingdom","portugal","netherlands","belgium",
    "sweden","norway","denmark","switzerland","austria","ireland","poland","greece","finland",
    "czech republic","hungary","romania","slovakia","slovenia","croatia","serbia","bulgaria",
    "estonia","latvia","lithuania"
]
regex = "|".join(EU_COUNTRIES)
mask_europa = vendas["ClientePaís"].astype(str).str.lower().str.contains(regex, na=False)
vendas_europa = (
    vendas[mask_europa].groupby("ClientePaís")["Vendas"]
    .sum().reset_index().sort_values("Vendas", ascending=False)
)
print("\nPergunta 10 - Vendas Europa por país:")
print(vendas_europa)

if not vendas_europa.empty:
    vendas_europa.plot(kind="bar", x="ClientePaís", y="Vendas", legend=False, figsize=(10,6), color="teal")
    plt.title("Vendas Europa por País")
    plt.ylabel("Vendas ($)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()