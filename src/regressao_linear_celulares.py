import os
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


load_dotenv()


# ---------------------------
# 1. Configuracoes principais
# ---------------------------
ARQUIVO_DADOS = os.getenv("ARQUIVO_DADOS", "data/celulares_kabum.csv")
ARQUIVO_HISTORICO = os.getenv(
    "ARQUIVO_HISTORICO",
    "data/historico_precos_celulares.csv",
)
MOSTRAR_GRAFICO = os.getenv("MOSTRAR_GRAFICO", "1") == "1"


def moeda(valor):
    texto = f"R$ {valor:,.2f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def escolher_opcao(nome, opcoes, valor_padrao):
    print(f"\nOpcoes de {nome}:")
    print(", ".join(str(opcao) for opcao in opcoes))
    escolha = input(f"Digite {nome} (Enter para usar {valor_padrao}): ").strip()

    if not escolha:
        return valor_padrao

    for opcao in opcoes:
        if str(opcao).lower() == escolha.lower().replace("gb", "").strip():
            return opcao

    print(f"Opcao nao encontrada. Usando {valor_padrao}.")
    return valor_padrao


# ---------------------------
# 2. Carregamento dos dados
# ---------------------------
dados = pd.read_csv(ARQUIVO_DADOS)
colunas = ["marca", "ram_gb", "armazenamento_gb", "camera_mp", "preco"]
dados = dados[colunas].dropna()

x = dados[["marca", "ram_gb", "armazenamento_gb", "camera_mp"]]
y = dados["preco"]


# ---------------------------
# 3. Criacao da Regressao Linear
# ---------------------------
transformador = ColumnTransformer(
    [
        ("marca", OneHotEncoder(handle_unknown="ignore"), ["marca"]),
        ("numeros", "passthrough", ["ram_gb", "armazenamento_gb", "camera_mp"]),
    ]
)

modelo = Pipeline(
    [
        ("transformador", transformador),
        ("regressao", LinearRegression()),
    ]
)

x_treino, x_teste, y_treino, y_teste = train_test_split(
    x,
    y,
    test_size=0.25,
    random_state=42,
)

modelo.fit(x_treino, y_treino)
previsoes_teste = modelo.predict(x_teste)


# ---------------------------
# 4. Previsao de um celular de exemplo
# ---------------------------
marcas_disponiveis = sorted(dados["marca"].astype(str).unique())
armazenamentos_disponiveis = sorted(
    valor
    for valor in dados["armazenamento_gb"].astype(int).unique()
    if valor >= 32
)

marca_escolhida = escolher_opcao(
    "marca",
    marcas_disponiveis,
    os.getenv("EXEMPLO_MARCA", "Samsung"),
)
armazenamento_escolhido = escolher_opcao(
    "armazenamento em GB",
    armazenamentos_disponiveis,
    os.getenv("EXEMPLO_ARMAZENAMENTO", "256"),
)

filtro_exemplo = dados[
    (dados["marca"].astype(str).str.lower() == str(marca_escolhida).lower())
    & (dados["armazenamento_gb"].astype(int) == int(armazenamento_escolhido))
]

if filtro_exemplo.empty:
    ram_exemplo = float(os.getenv("EXEMPLO_RAM", "8"))
    camera_exemplo = float(os.getenv("EXEMPLO_CAMERA", "50"))
else:
    ram_exemplo = float(filtro_exemplo["ram_gb"].mode().iloc[0])
    camera_exemplo = float(filtro_exemplo["camera_mp"].mode().iloc[0])

celular_exemplo = pd.DataFrame(
    [
        {
            "marca": marca_escolhida,
            "ram_gb": ram_exemplo,
            "armazenamento_gb": float(armazenamento_escolhido),
            "camera_mp": camera_exemplo,
        }
    ]
)

preco_previsto = modelo.predict(celular_exemplo)[0]


# ---------------------------
# 5. Tendencia real do historico
# ---------------------------
historico = pd.read_csv(ARQUIVO_HISTORICO)
historico["data_coleta_dia"] = pd.to_datetime(historico["data_coleta_dia"])

primeira_data = historico["data_coleta_dia"].min()
ultima_data = historico["data_coleta_dia"].max()
quantidade_dias = (ultima_data - primeira_data).days
if quantidade_dias <= 0:
    raise ValueError("O historico precisa ter pelo menos duas datas diferentes.")

primeiro_dia = historico[historico["data_coleta_dia"] == primeira_data]
ultimo_dia = historico[historico["data_coleta_dia"] == ultima_data]

comparacao = primeiro_dia[["codigo", "preco"]].merge(
    ultimo_dia[["codigo", "preco"]],
    on="codigo",
    suffixes=("_inicial", "_final"),
)
if comparacao.empty:
    raise ValueError("Nao existem celulares iguais para comparar no historico.")

media_inicial = comparacao["preco_inicial"].mean()
media_final = comparacao["preco_final"].mean()
taxa_diaria = (media_final / media_inicial) ** (1 / quantidade_dias) - 1


# ---------------------------
# 6. Projecao para os proximos dias
# ---------------------------
dias_futuros = input("Digite quantos dias deseja projetar (exemplo: 30): ").strip()
dias_futuros = int(dias_futuros or "30")
preco_futuro = preco_previsto * (1 + taxa_diaria) ** dias_futuros


# ---------------------------
# 7. Resultados no terminal
# ---------------------------
mae = mean_absolute_error(y_teste, previsoes_teste)
r2 = r2_score(y_teste, previsoes_teste)

print("\nResumo do modelo")
print("----------------")
print(f"Celulares usados no treinamento: {len(dados)}")
print(f"Media atual dos celulares: {moeda(y.mean())}")
print(f"Erro medio absoluto (MAE): {moeda(mae)}")
print(f"R2: {r2:.3f}")
print()
print("Previsao do celular de exemplo")
print("-----------------------------")
print(celular_exemplo.to_string(index=False))
print(f"Preco estimado hoje: {moeda(preco_previsto)}")
print(f"Preco projetado para {dias_futuros} dias: {moeda(preco_futuro)}")
print(f"Historico analisado: {primeira_data.date()} ate {ultima_data.date()}")
print(f"Celulares iguais comparados no historico: {len(comparacao)}")
print(f"Variacao media diaria do historico: {taxa_diaria * 100:.3f}%")


# ---------------------------
# 8. Grafico simples
# ---------------------------
Path("reports").mkdir(exist_ok=True)
plt.figure(figsize=(8, 6))
plt.scatter(y_teste, previsoes_teste, alpha=0.7)
menor_preco = min(y_teste.min(), previsoes_teste.min())
maior_preco = max(y_teste.max(), previsoes_teste.max())
plt.plot(
    [menor_preco, maior_preco],
    [menor_preco, maior_preco],
    color="red",
    linestyle="--",
    label="Previsao ideal",
)
plt.title("Preco real x preco previsto")
plt.xlabel("Preco real (R$)")
plt.ylabel("Preco previsto pelo modelo (R$)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig("reports/grafico_real_vs_previsto.png", dpi=150)

if MOSTRAR_GRAFICO:
    plt.show()
