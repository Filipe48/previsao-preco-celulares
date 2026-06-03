import html
import json
import os
import re
import time
import unicodedata
from datetime import datetime
from urllib.parse import quote

import pandas as pd
import requests
from dotenv import load_dotenv


load_dotenv()


# ---------------------------
# 1. Configuracoes principais
# ---------------------------
BUSCAS = [termo.strip() for termo in os.getenv("BUSCAS", "").split(";") if termo.strip()]
PAGINAS_POR_BUSCA = int(os.getenv("PAGINAS_POR_BUSCA", "5"))
INTERVALO_SEGUNDOS = float(os.getenv("INTERVALO_SEGUNDOS", "0.3"))
ARQUIVO_DADOS = os.getenv("ARQUIVO_DADOS", "data/celulares_kabum.csv")
ARQUIVO_HISTORICO = os.getenv(
    "ARQUIVO_HISTORICO",
    "data/historico_precos_celulares.csv",
)
URL_BASE = os.getenv("KABUM_BASE_URL", "https://www.kabum.com.br/busca")
USER_AGENT = os.getenv("USER_AGENT", "Mozilla/5.0")

COLUNAS = [
    "codigo",
    "titulo",
    "marca",
    "ram_gb",
    "armazenamento_gb",
    "camera_mp",
    "preco",
    "data_coleta_dia",
]

ARMAZENAMENTOS_VALIDOS = {8, 16, 32, 64, 128, 256, 512, 1024}


# ---------------------------
# 2. Funcoes para tratar texto
# ---------------------------
def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(letra for letra in texto if not unicodedata.combining(letra))
    return texto.lower()


def extrair_ram(texto):
    texto = normalizar(texto)
    padroes = [
        r"(\d{1,2})\s*gb\s*(?:de\s*)?ram",
        r"ram\s*(?:de\s*)?(\d{1,2})\s*gb",
    ]
    for padrao in padroes:
        resultado = re.search(padrao, texto)
        if resultado:
            return int(resultado.group(1))
    return None


def extrair_armazenamento(texto):
    texto = normalizar(texto)
    candidatos = []

    for resultado in re.finditer(r"(\d+(?:[.,]\d+)?)\s*tb", texto):
        valor_tb = float(resultado.group(1).replace(",", "."))
        candidatos.append(int(valor_tb * 1024))

    for resultado in re.finditer(r"(\d{1,4})\s*gb", texto):
        inicio, fim = resultado.span()
        capacidade = int(resultado.group(1))
        antes = texto[max(0, inicio - 15) : inicio]
        depois = texto[fim : fim + 15]
        pertence_a_ram = re.search(r"ram\s*$", antes) or re.match(
            r"\s*(?:de\s*)?ram\b",
            depois,
        )

        if capacidade in ARMAZENAMENTOS_VALIDOS and not pertence_a_ram:
            candidatos.append(capacidade)

    return max(candidatos) if candidatos else None


def extrair_camera(texto):
    texto = normalizar(texto)
    cameras = [int(valor) for valor in re.findall(r"(\d{1,3})\s*mp", texto)]
    cameras = [camera for camera in cameras if 2 <= camera <= 200]
    return max(cameras) if cameras else None


def extrair_marca(produto):
    marca = (produto.get("manufacturer") or {}).get("name", "")
    titulo = normalizar(produto.get("name", ""))

    if normalizar(marca) in {"", "outros", "outras", "nao informado"}:
        for nome in ["Samsung", "Motorola", "Xiaomi", "Apple", "Realme", "Infinix"]:
            if normalizar(nome) in titulo or (nome == "Apple" and "iphone" in titulo):
                return nome

    return marca or "Nao informado"


# ---------------------------
# 3. Busca dos produtos na KaBuM
# ---------------------------
def produto_valido(produto):
    categoria = normalizar(produto.get("category", ""))
    titulo = normalizar(produto.get("name", ""))
    termos_usados = [
        "usado",
        "seminovo",
        "openbox",
        "open box",
        "recondicionado",
        "como novo",
        "trocafone",
    ]

    eh_smartphone = categoria.startswith("celular & smartphone/smartphones")
    eh_usado = any(termo in titulo for termo in termos_usados)
    return eh_smartphone and not eh_usado


def buscar_pagina(termo, pagina):
    url = f"{URL_BASE.rstrip('/')}/{quote(termo)}?page_number={pagina}"
    resposta = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
    resposta.raise_for_status()
    resposta.encoding = "utf-8"

    resultado = re.search(
        r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',
        resposta.text,
        re.DOTALL,
    )
    if not resultado:
        return []

    dados = json.loads(html.unescape(resultado.group(1)))
    return dados["props"]["pageProps"]["data"]["catalogServer"]["data"]


def transformar_produto(produto, data_coleta):
    titulo = produto.get("name", "")
    descricao = re.sub(r"<[^>]+>", " ", produto.get("description", ""))
    texto = f"{titulo} {descricao}"

    return {
        "codigo": produto.get("code"),
        "titulo": titulo,
        "marca": extrair_marca(produto),
        "ram_gb": extrair_ram(texto),
        "armazenamento_gb": extrair_armazenamento(titulo),
        "camera_mp": extrair_camera(texto),
        "preco": produto.get("priceWithDiscount") or produto.get("price"),
        "data_coleta_dia": data_coleta,
    }


# ---------------------------
# 4. Salvamento dos arquivos CSV
# ---------------------------
def salvar_dados(registros):
    os.makedirs("data", exist_ok=True)
    dados_atuais = pd.DataFrame(registros, columns=COLUNAS)
    dados_atuais = dados_atuais.dropna().drop_duplicates(subset=["codigo"])
    dados_atuais.to_csv(ARQUIVO_DADOS, index=False, encoding="utf-8")

    if os.path.exists(ARQUIVO_HISTORICO):
        historico = pd.read_csv(ARQUIVO_HISTORICO)
        historico = historico[COLUNAS]
        historico = pd.concat([historico, dados_atuais], ignore_index=True)
    else:
        historico = dados_atuais.copy()

    historico = historico.drop_duplicates(
        subset=["codigo", "data_coleta_dia"],
        keep="last",
    )
    historico.to_csv(ARQUIVO_HISTORICO, index=False, encoding="utf-8")
    return len(dados_atuais), len(historico)


# ---------------------------
# 5. Execucao da coleta
# ---------------------------
def main():
    data_coleta = datetime.now().strftime("%Y-%m-%d")
    registros = []

    for termo in BUSCAS:
        print(f"Buscando: {termo}")
        for pagina in range(1, PAGINAS_POR_BUSCA + 1):
            produtos = buscar_pagina(termo, pagina)
            validos = [produto for produto in produtos if produto_valido(produto)]
            registros.extend(transformar_produto(produto, data_coleta) for produto in validos)
            print(f"  Pagina {pagina}: {len(validos)} produtos validos")
            time.sleep(INTERVALO_SEGUNDOS)

    total_atual, total_historico = salvar_dados(registros)
    print(f"\nCelulares salvos hoje: {total_atual}")
    print(f"Registros no historico: {total_historico}")
    print(f"Arquivo atual: {ARQUIVO_DADOS}")
    print(f"Arquivo historico: {ARQUIVO_HISTORICO}")


if __name__ == "__main__":
    main()
