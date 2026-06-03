# Explicacao linha por linha do projeto

Este documento foi feito para ajudar na apresentacao do projeto de previsao de preco de celulares.

A ideia principal do projeto e:

1. Coletar celulares em paginas publicas da KaBuM.
2. Extrair informacoes importantes: marca, RAM, armazenamento, camera e preco.
3. Salvar os dados em arquivos CSV.
4. Treinar um modelo de Regressao Linear.
5. Permitir escolher marca e armazenamento.
6. Estimar o preco atual pelo modelo.
7. Projetar o preco futuro usando a variacao real do historico coletado.
8. Mostrar um grafico comparando preco real e preco previsto.

## Ordem dos arquivos

Os arquivos mais importantes sao:

```text
.env.example
requirements.txt
src/coletar_dados_1.py
src/regressao_linear_celulares.py
data/celulares_kabum.csv
data/historico_precos_celulares.csv
reports/grafico_real_vs_previsto.png
```

Para apresentar, a ordem mais facil e:

1. Mostrar o `.env.example`.
2. Mostrar o `requirements.txt`.
3. Explicar o `src/coletar_dados_1.py`.
4. Mostrar os CSVs dentro da pasta `data`.
5. Explicar o `src/regressao_linear_celulares.py`.
6. Rodar a previsao e mostrar o grafico.

---

# 1. Arquivo `.env.example`

Esse arquivo guarda configuracoes do projeto. Ele evita deixar valores fixos dentro do codigo.

| Linha | Explicacao |
|---|---|
| 1 | Comentario dizendo que este arquivo pode ser copiado para `.env`. |
| 2 | Define os termos pesquisados na KaBuM. Cada termo e separado por `;`. |
| 3 | Define quantas paginas serao buscadas para cada termo. |
| 4 | Define o intervalo entre uma pagina e outra, em segundos. |
| 5 | Define onde sera salvo o CSV com a coleta mais recente. |
| 6 | Define onde sera salvo o CSV com o historico de precos. |
| 7 | Define a URL base usada para buscar produtos na KaBuM. |
| 8 | Define o `User-Agent`, que identifica a requisicao feita pelo Python. |
| 9 | Linha em branco para organizar o arquivo. |
| 10 | Define se o grafico deve aparecer na tela. `1` significa sim. |
| 11 | Define a marca padrao usada na previsao, caso o usuario aperte Enter. |
| 12 | Define a RAM padrao, usada se nao houver dados suficientes para a escolha feita. |
| 13 | Define o armazenamento padrao, usado se o usuario apertar Enter. |
| 14 | Define a camera padrao, usada se nao houver dados suficientes para a escolha feita. |

Fala simples para apresentar:

> O `.env` deixa o projeto mais organizado, porque eu consigo alterar buscas, caminhos dos arquivos e valores padrao sem mudar o codigo principal.

---

# 2. Arquivo `requirements.txt`

Esse arquivo lista as bibliotecas que o projeto precisa instalar.

| Linha | Explicacao |
|---|---|
| 1 | `pandas` e usado para trabalhar com tabelas e arquivos CSV. |
| 2 | `requests` e usado para acessar as paginas da internet. |
| 3 | `python-dotenv` e usado para carregar as configuracoes do `.env`. |
| 4 | `scikit-learn` e usado para criar e treinar o modelo de Machine Learning. |
| 5 | `matplotlib` e usado para gerar e mostrar o grafico. |

Comando para instalar:

```powershell
pip install -r requirements.txt
```

---

# 3. Arquivo `src/coletar_dados_1.py`

Esse e o script responsavel pela coleta dos dados.

Ele acessa a KaBuM, pega os produtos encontrados, filtra apenas smartphones validos, extrai as informacoes principais e salva os CSVs.

## Linhas 1 a 15 - Importacoes e `.env`

| Linha | Codigo | Explicacao |
|---|---|---|
| 1 | `import html` | Permite tratar textos HTML, principalmente para decodificar o JSON encontrado na pagina. |
| 2 | `import json` | Permite converter texto JSON em dicionario/lista do Python. |
| 3 | `import os` | Permite acessar variaveis de ambiente, como as configuracoes do `.env`. |
| 4 | `import re` | Permite usar expressoes regulares para procurar RAM, armazenamento e camera nos textos. |
| 5 | `import time` | Permite pausar o codigo entre uma busca e outra. |
| 6 | `import unicodedata` | Permite remover acentos dos textos para facilitar comparacoes. |
| 7 | `from datetime import datetime` | Permite pegar a data atual da coleta. |
| 8 | `from urllib.parse import quote` | Permite transformar termos com espaco em formato aceito na URL. |
| 10 | `import pandas as pd` | Importa o pandas para criar e salvar tabelas CSV. |
| 11 | `import requests` | Importa a biblioteca que acessa paginas da internet. |
| 12 | `from dotenv import load_dotenv` | Importa a funcao que le o arquivo `.env`. |
| 15 | `load_dotenv()` | Carrega as configuracoes do `.env` para o programa. |

## Linhas 18 a 43 - Configuracoes principais

| Linha | Codigo | Explicacao |
|---|---|---|
| 18 a 20 | Comentarios | Separam visualmente a parte de configuracoes. |
| 21 | `BUSCAS = ...` | Le a variavel `BUSCAS`, separa os termos por `;` e remove espacos vazios. |
| 22 | `PAGINAS_POR_BUSCA = ...` | Le a quantidade de paginas que serao coletadas para cada termo. |
| 23 | `INTERVALO_SEGUNDOS = ...` | Le o tempo de pausa entre as requisicoes. |
| 24 | `ARQUIVO_DADOS = ...` | Define o caminho do arquivo com a coleta atual. |
| 25 a 28 | `ARQUIVO_HISTORICO = ...` | Define o caminho do arquivo que guarda o historico por data. |
| 29 | `URL_BASE = ...` | Define a URL base das buscas da KaBuM. |
| 30 | `USER_AGENT = ...` | Define a identificacao enviada na requisicao HTTP. |
| 32 a 41 | `COLUNAS = [...]` | Define as colunas que serao salvas nos CSVs. |
| 43 | `ARMAZENAMENTOS_VALIDOS = ...` | Define quais valores podem ser considerados armazenamento real do celular. |

Fala importante:

> A lista `ARMAZENAMENTOS_VALIDOS` ajuda a evitar que o sistema confunda qualquer numero com armazenamento. Por exemplo: 32GB, 64GB, 128GB e assim por diante.

## Linhas 49 a 52 - Funcao `normalizar`

| Linha | Codigo | Explicacao |
|---|---|---|
| 49 | `def normalizar(texto):` | Cria uma funcao para padronizar textos. |
| 50 | `unicodedata.normalize(...)` | Separa letras dos acentos. |
| 51 | `"".join(...)` | Remove os acentos do texto. |
| 52 | `return texto.lower()` | Retorna o texto em minusculo. |

Exemplo:

```text
Samsung Galaxy -> samsung galaxy
Memoria -> memoria
```

Essa funcao deixa as comparacoes mais faceis.

## Linhas 55 a 65 - Funcao `extrair_ram`

| Linha | Codigo | Explicacao |
|---|---|---|
| 55 | `def extrair_ram(texto):` | Cria a funcao que tenta encontrar a memoria RAM no texto do produto. |
| 56 | `texto = normalizar(texto)` | Padroniza o texto antes de procurar informacoes. |
| 57 a 60 | `padroes = [...]` | Define dois formatos aceitos: `8GB RAM` e `RAM 8GB`. |
| 61 | `for padrao in padroes:` | Testa cada padrao da lista. |
| 62 | `resultado = re.search(...)` | Procura o padrao no texto. |
| 63 | `if resultado:` | Verifica se encontrou alguma RAM. |
| 64 | `return int(...)` | Retorna o numero encontrado como inteiro. |
| 65 | `return None` | Se nao encontrar RAM, retorna vazio. |

Fala simples:

> Aqui eu uso expressao regular para extrair a RAM automaticamente do titulo ou descricao do produto.

## Linhas 68 a 89 - Funcao `extrair_armazenamento`

| Linha | Codigo | Explicacao |
|---|---|---|
| 68 | `def extrair_armazenamento(texto):` | Cria a funcao que encontra o armazenamento do celular. |
| 69 | `texto = normalizar(texto)` | Padroniza o texto. |
| 70 | `candidatos = []` | Cria uma lista para guardar possiveis valores de armazenamento. |
| 72 | `for resultado in re.finditer(... "tb" ...)` | Procura valores escritos em TB. |
| 73 | `valor_tb = float(...)` | Converte o valor em TB para numero decimal. |
| 74 | `candidatos.append(int(valor_tb * 1024))` | Transforma TB em GB. Exemplo: 1TB vira 1024GB. |
| 76 | `for resultado in re.finditer(... "gb" ...)` | Procura valores escritos em GB. |
| 77 | `inicio, fim = resultado.span()` | Guarda a posicao onde o valor apareceu no texto. |
| 78 | `capacidade = int(...)` | Converte o numero encontrado em inteiro. |
| 79 | `antes = ...` | Pega uma parte do texto antes do numero encontrado. |
| 80 | `depois = ...` | Pega uma parte do texto depois do numero encontrado. |
| 81 a 84 | `pertence_a_ram = ...` | Verifica se o GB encontrado esta ligado a palavra RAM. |
| 86 | `if capacidade in ... and not pertence_a_ram:` | Aceita o numero apenas se for armazenamento valido e nao for RAM. |
| 87 | `candidatos.append(capacidade)` | Adiciona o armazenamento encontrado na lista. |
| 89 | `return max(candidatos) ...` | Retorna o maior valor encontrado ou `None` se nao encontrar nada. |

Fala importante:

> Essa parte foi feita para evitar confusao entre RAM e armazenamento. Se aparecer `8GB RAM`, o codigo entende que e RAM, nao armazenamento.

## Linhas 92 a 96 - Funcao `extrair_camera`

| Linha | Codigo | Explicacao |
|---|---|---|
| 92 | `def extrair_camera(texto):` | Cria a funcao que tenta encontrar a camera do celular. |
| 93 | `texto = normalizar(texto)` | Padroniza o texto. |
| 94 | `re.findall(... "mp" ...)` | Procura numeros acompanhados de `MP`. |
| 95 | `cameras = [...]` | Mantem apenas valores entre 2MP e 200MP. |
| 96 | `return max(...)` | Retorna a maior camera encontrada ou `None`. |

Fala simples:

> O codigo pega a maior camera encontrada, porque geralmente o anuncio mostra varias cameras, mas a principal costuma ser a de maior MP.

## Linhas 99 a 108 - Funcao `extrair_marca`

| Linha | Codigo | Explicacao |
|---|---|---|
| 99 | `def extrair_marca(produto):` | Cria a funcao que identifica a marca do produto. |
| 100 | `marca = ...` | Tenta pegar a marca enviada pela propria KaBuM. |
| 101 | `titulo = normalizar(...)` | Normaliza o titulo do produto. |
| 103 | `if normalizar(marca) in ...` | Verifica se a marca esta vazia ou generica. |
| 104 | `for nome in [...]` | Testa marcas conhecidas no titulo. |
| 105 | `if normalizar(nome) in titulo ...` | Verifica se o nome da marca aparece no titulo. |
| 106 | `return nome` | Retorna a marca encontrada no titulo. |
| 108 | `return marca or "Nao informado"` | Se ja tinha marca, retorna ela; senao, usa `Nao informado`. |

## Linhas 114 a 129 - Funcao `produto_valido`

| Linha | Codigo | Explicacao |
|---|---|---|
| 114 | `def produto_valido(produto):` | Cria a funcao que decide se o produto deve entrar na base. |
| 115 | `categoria = ...` | Pega e normaliza a categoria do produto. |
| 116 | `titulo = ...` | Pega e normaliza o titulo do produto. |
| 117 a 125 | `termos_usados = [...]` | Lista palavras que indicam produto usado, seminovo ou recondicionado. |
| 127 | `eh_smartphone = ...` | Verifica se a categoria comeca como smartphone. |
| 128 | `eh_usado = any(...)` | Verifica se o titulo possui algum termo de usado/seminovo. |
| 129 | `return eh_smartphone and not eh_usado` | Aceita apenas smartphones novos. |

Fala simples:

> Esse filtro evita que acessorios, tablets ou celulares usados entrem no treinamento.

## Linhas 132 a 147 - Funcao `buscar_pagina`

| Linha | Codigo | Explicacao |
|---|---|---|
| 132 | `def buscar_pagina(termo, pagina):` | Cria a funcao que acessa uma pagina de busca. |
| 133 | `url = ...` | Monta a URL usando o termo pesquisado e o numero da pagina. |
| 134 | `requests.get(...)` | Faz a requisicao para a pagina da KaBuM. |
| 135 | `resposta.raise_for_status()` | Gera erro se a pagina responder com problema. |
| 136 | `resposta.encoding = "utf-8"` | Garante leitura correta dos caracteres. |
| 138 a 142 | `re.search(...)` | Procura o JSON da pagina dentro da tag `__NEXT_DATA__`. |
| 143 | `if not resultado:` | Verifica se o JSON nao foi encontrado. |
| 144 | `return []` | Retorna lista vazia se nao encontrar produtos. |
| 146 | `json.loads(...)` | Converte o texto JSON para estrutura Python. |
| 147 | `return dados[...]` | Retorna a lista de produtos encontrada na pagina. |

Fala importante:

> A KaBuM carrega os produtos dentro de um JSON na propria pagina. O codigo nao inventa os dados; ele le os produtos que a pagina publica retorna.

## Linhas 150 a 164 - Funcao `transformar_produto`

| Linha | Codigo | Explicacao |
|---|---|---|
| 150 | `def transformar_produto(produto, data_coleta):` | Cria a funcao que transforma um produto em uma linha da tabela. |
| 151 | `titulo = produto.get("name", "")` | Pega o titulo do produto. |
| 152 | `descricao = re.sub(...)` | Remove tags HTML da descricao. |
| 153 | `texto = f"{titulo} {descricao}"` | Junta titulo e descricao para facilitar a extracao. |
| 155 | `return {` | Comeca a montar o dicionario que vira uma linha do CSV. |
| 156 | `"codigo": produto.get("code")` | Salva o codigo unico do produto. |
| 157 | `"titulo": titulo` | Salva o titulo do produto. |
| 158 | `"marca": extrair_marca(produto)` | Salva a marca extraida. |
| 159 | `"ram_gb": extrair_ram(texto)` | Salva a RAM extraida do titulo/descricao. |
| 160 | `"armazenamento_gb": extrair_armazenamento(titulo)` | Salva o armazenamento extraido do titulo. |
| 161 | `"camera_mp": extrair_camera(texto)` | Salva a camera extraida do texto. |
| 162 | `"preco": ...` | Salva o preco com desconto ou o preco normal. |
| 163 | `"data_coleta_dia": data_coleta` | Salva a data da coleta. |
| 164 | `}` | Fecha o dicionario. |

## Linhas 170 a 188 - Funcao `salvar_dados`

| Linha | Codigo | Explicacao |
|---|---|---|
| 170 | `def salvar_dados(registros):` | Cria a funcao que salva os dados coletados. |
| 171 | `os.makedirs("data", exist_ok=True)` | Cria a pasta `data` se ela ainda nao existir. |
| 172 | `pd.DataFrame(...)` | Transforma a lista de registros em tabela. |
| 173 | `dropna().drop_duplicates(...)` | Remove linhas incompletas e produtos repetidos na coleta atual. |
| 174 | `to_csv(ARQUIVO_DADOS, ...)` | Salva o CSV da coleta mais recente. |
| 176 | `if os.path.exists(...)` | Verifica se o arquivo historico ja existe. |
| 177 | `pd.read_csv(...)` | Le o historico antigo. |
| 178 | `historico = historico[COLUNAS]` | Garante que o historico fique com as colunas certas. |
| 179 | `pd.concat(...)` | Junta o historico antigo com a coleta atual. |
| 180 | `else:` | Caso o historico ainda nao exista. |
| 181 | `historico = dados_atuais.copy()` | Comeca o historico com os dados atuais. |
| 183 a 186 | `drop_duplicates(...)` | Evita repetir o mesmo celular no mesmo dia. |
| 187 | `historico.to_csv(...)` | Salva o arquivo historico atualizado. |
| 188 | `return len(...)` | Retorna a quantidade salva hoje e a quantidade total no historico. |

Fala simples:

> O projeto tem dois CSVs: um com a coleta atual e outro historico, que acumula os precos por dia.

## Linhas 194 a 215 - Funcao principal

| Linha | Codigo | Explicacao |
|---|---|---|
| 194 | `def main():` | Cria a funcao principal da coleta. |
| 195 | `data_coleta = ...` | Pega a data atual no formato `ano-mes-dia`. |
| 196 | `registros = []` | Cria uma lista vazia para guardar os produtos coletados. |
| 198 | `for termo in BUSCAS:` | Passa por cada termo de busca do `.env`. |
| 199 | `print(...)` | Mostra no terminal qual termo esta sendo buscado. |
| 200 | `for pagina in range(...)` | Passa pelas paginas configuradas. |
| 201 | `produtos = buscar_pagina(...)` | Busca os produtos daquela pagina. |
| 202 | `validos = [...]` | Filtra apenas os produtos validos. |
| 203 | `registros.extend(...)` | Transforma os produtos validos e adiciona na lista. |
| 204 | `print(...)` | Mostra quantos produtos validos foram encontrados na pagina. |
| 205 | `time.sleep(...)` | Aguarda um pouco antes da proxima requisicao. |
| 207 | `salvar_dados(registros)` | Salva a coleta atual e atualiza o historico. |
| 208 a 211 | `print(...)` | Mostra o resumo final no terminal. |
| 214 | `if __name__ == "__main__":` | Verifica se o arquivo foi executado diretamente. |
| 215 | `main()` | Chama a funcao principal. |

---

# 4. Arquivo `src/regressao_linear_celulares.py`

Esse e o script responsavel por treinar a Regressao Linear, pedir as escolhas do usuario, projetar preco futuro e gerar o grafico.

## Linhas 1 a 15 - Importacoes e `.env`

| Linha | Codigo | Explicacao |
|---|---|---|
| 1 | `import os` | Permite ler configuracoes do `.env`. |
| 2 | `from pathlib import Path` | Permite criar pastas de forma simples. |
| 4 | `import matplotlib.pyplot as plt` | Importa a biblioteca usada no grafico. |
| 5 | `import pandas as pd` | Importa o pandas para trabalhar com os CSVs. |
| 6 | `from dotenv import load_dotenv` | Importa a funcao que carrega o `.env`. |
| 7 | `from sklearn.compose import ColumnTransformer` | Permite aplicar transformacoes diferentes em colunas diferentes. |
| 8 | `from sklearn.linear_model import LinearRegression` | Importa o modelo de Regressao Linear. |
| 9 | `from sklearn.metrics import mean_absolute_error, r2_score` | Importa metricas para avaliar o modelo. |
| 10 | `from sklearn.model_selection import train_test_split` | Importa a funcao que separa treino e teste. |
| 11 | `from sklearn.pipeline import Pipeline` | Permite montar uma sequencia de passos do modelo. |
| 12 | `from sklearn.preprocessing import OneHotEncoder` | Permite transformar marca em numeros. |
| 15 | `load_dotenv()` | Carrega as configuracoes do `.env`. |

## Linhas 18 a 31 - Configuracoes e funcao `moeda`

| Linha | Codigo | Explicacao |
|---|---|---|
| 18 a 20 | Comentarios | Separam a parte de configuracoes. |
| 21 | `ARQUIVO_DADOS = ...` | Define o arquivo da coleta atual. |
| 22 a 25 | `ARQUIVO_HISTORICO = ...` | Define o arquivo do historico de precos. |
| 26 | `MOSTRAR_GRAFICO = ...` | Define se o grafico deve abrir na tela. |
| 29 | `def moeda(valor):` | Cria uma funcao para formatar valores em reais. |
| 30 | `texto = f"R$ {valor:,.2f}"` | Formata o numero com duas casas decimais. |
| 31 | `return texto.replace(...)` | Troca ponto e virgula para o padrao brasileiro. |

Exemplo:

```text
1539.2 -> R$ 1.539,20
```

## Linhas 34 a 47 - Funcao `escolher_opcao`

| Linha | Codigo | Explicacao |
|---|---|---|
| 34 | `def escolher_opcao(nome, opcoes, valor_padrao):` | Cria uma funcao para o usuario escolher marca ou armazenamento. |
| 35 | `print(...)` | Mostra o nome da opcao no terminal. |
| 36 | `print(", ".join(...))` | Mostra as opcoes disponiveis. |
| 37 | `input(...)` | Pede a escolha do usuario. |
| 39 | `if not escolha:` | Verifica se o usuario apertou Enter. |
| 40 | `return valor_padrao` | Usa o valor padrao se nada foi digitado. |
| 42 | `for opcao in opcoes:` | Percorre as opcoes disponiveis. |
| 43 | `if str(opcao)...` | Compara a escolha digitada com cada opcao. |
| 44 | `return opcao` | Retorna a opcao encontrada. |
| 46 | `print(...)` | Avisa se a opcao nao foi encontrada. |
| 47 | `return valor_padrao` | Usa o valor padrao quando a escolha nao existe. |

Fala simples:

> Essa funcao deixa o programa interativo, porque o usuario pode escolher a marca e o armazenamento pelo terminal.

## Linhas 50 a 58 - Carregamento dos dados

| Linha | Codigo | Explicacao |
|---|---|---|
| 50 a 52 | Comentarios | Separam a parte de carregamento dos dados. |
| 53 | `dados = pd.read_csv(ARQUIVO_DADOS)` | Le o CSV da coleta atual. |
| 54 | `colunas = [...]` | Define quais colunas serao usadas no modelo. |
| 55 | `dados = dados[colunas].dropna()` | Mantem apenas as colunas importantes e remove linhas incompletas. |
| 57 | `x = dados[[...]]` | Define as caracteristicas usadas para prever o preco. |
| 58 | `y = dados["preco"]` | Define o valor que o modelo precisa aprender a prever. |

Fala importante:

> Em Machine Learning, `x` sao as informacoes de entrada e `y` e o resultado que queremos prever.

## Linhas 61 a 86 - Criacao e treino da Regressao Linear

| Linha | Codigo | Explicacao |
|---|---|---|
| 61 a 63 | Comentarios | Separam a criacao do modelo. |
| 64 | `transformador = ColumnTransformer(` | Comeca a configurar como as colunas serao tratadas. |
| 66 | `("marca", OneHotEncoder(...), ["marca"])` | Transforma a marca, que e texto, em valores numericos. |
| 67 | `("numeros", "passthrough", [...])` | Mantem RAM, armazenamento e camera como numeros. |
| 69 | `)` | Fecha o `ColumnTransformer`. |
| 71 | `modelo = Pipeline(` | Comeca a montar o modelo completo em etapas. |
| 73 | `("transformador", transformador)` | Primeira etapa: preparar os dados. |
| 74 | `("regressao", LinearRegression())` | Segunda etapa: aplicar a Regressao Linear. |
| 76 | `)` | Fecha o `Pipeline`. |
| 78 a 83 | `train_test_split(...)` | Separa os dados em treino e teste. |
| 81 | `test_size=0.25` | Usa 25% dos dados para teste. |
| 82 | `random_state=42` | Mantem a divisao sempre igual ao rodar de novo. |
| 85 | `modelo.fit(...)` | Treina o modelo com os dados de treino. |
| 86 | `modelo.predict(...)` | Faz previsoes nos dados de teste. |

Fala simples:

> A Regressao Linear tenta encontrar uma relacao matematica entre as caracteristicas do celular e o preco.

## Linhas 89 a 133 - Escolha do celular de exemplo

| Linha | Codigo | Explicacao |
|---|---|---|
| 89 a 91 | Comentarios | Separam a parte da previsao de exemplo. |
| 92 | `marcas_disponiveis = ...` | Pega todas as marcas existentes na base e ordena. |
| 93 a 97 | `armazenamentos_disponiveis = ...` | Pega os armazenamentos existentes e mostra apenas valores a partir de 32GB. |
| 99 a 103 | `marca_escolhida = ...` | Pede ao usuario a marca desejada. |
| 104 a 108 | `armazenamento_escolhido = ...` | Pede ao usuario o armazenamento desejado. |
| 110 a 113 | `filtro_exemplo = dados[...]` | Filtra a base pela marca e armazenamento escolhidos. |
| 115 | `if filtro_exemplo.empty:` | Verifica se nao encontrou celulares com essa combinacao. |
| 116 | `ram_exemplo = ...` | Usa a RAM padrao do `.env` se nao houver dados filtrados. |
| 117 | `camera_exemplo = ...` | Usa a camera padrao do `.env` se nao houver dados filtrados. |
| 118 | `else:` | Caso tenha encontrado celulares parecidos. |
| 119 | `ram_exemplo = ...mode()...` | Usa a RAM mais comum entre celulares da marca e armazenamento escolhidos. |
| 120 | `camera_exemplo = ...mode()...` | Usa a camera mais comum entre celulares da marca e armazenamento escolhidos. |
| 122 a 131 | `celular_exemplo = pd.DataFrame(...)` | Monta uma tabela com um unico celular para prever. |
| 125 | `"marca": marca_escolhida` | Coloca a marca escolhida pelo usuario. |
| 126 | `"ram_gb": ram_exemplo` | Coloca a RAM calculada automaticamente. |
| 127 | `"armazenamento_gb": ...` | Coloca o armazenamento escolhido. |
| 128 | `"camera_mp": camera_exemplo` | Coloca a camera calculada automaticamente. |
| 133 | `preco_previsto = modelo.predict(...)[0]` | Usa o modelo para estimar o preco atual desse celular. |

Fala importante:

> O usuario escolhe marca e armazenamento. A RAM e a camera sao preenchidas automaticamente com os valores mais comuns encontrados na propria base para aquela combinacao.

## Linhas 136 a 161 - Tendencia real do historico

| Linha | Codigo | Explicacao |
|---|---|---|
| 136 a 138 | Comentarios | Separam a parte de analise do historico. |
| 139 | `historico = pd.read_csv(...)` | Le o CSV com os precos acumulados por data. |
| 140 | `pd.to_datetime(...)` | Converte a coluna de data para formato de data real. |
| 142 | `primeira_data = ...min()` | Pega a primeira data existente no historico. |
| 143 | `ultima_data = ...max()` | Pega a ultima data existente no historico. |
| 144 | `quantidade_dias = ...` | Calcula quantos dias existem entre a primeira e a ultima coleta. |
| 145 | `if quantidade_dias <= 0:` | Verifica se o historico tem pelo menos duas datas. |
| 146 | `raise ValueError(...)` | Mostra erro se so houver uma data coletada. |
| 148 | `primeiro_dia = ...` | Filtra os registros da primeira data. |
| 149 | `ultimo_dia = ...` | Filtra os registros da ultima data. |
| 151 a 155 | `merge(...)` | Junta os mesmos celulares pelo codigo para comparar preco inicial e final. |
| 156 | `if comparacao.empty:` | Verifica se nao existem celulares iguais nas duas datas. |
| 157 | `raise ValueError(...)` | Mostra erro se nao for possivel comparar. |
| 159 | `media_inicial = ...` | Calcula a media de preco dos celulares no primeiro dia. |
| 160 | `media_final = ...` | Calcula a media de preco dos celulares no ultimo dia. |
| 161 | `taxa_diaria = ...` | Calcula a variacao media diaria dos precos no historico. |

Fala simples:

> Para projetar o futuro, o codigo compara os mesmos celulares entre a primeira e a ultima data coletada. Assim ele usa uma tendencia real da base, nao uma taxa inventada.

## Linhas 164 a 169 - Projecao para os proximos dias

| Linha | Codigo | Explicacao |
|---|---|---|
| 164 a 166 | Comentarios | Separam a parte da projecao futura. |
| 167 | `input(...)` | Pergunta quantos dias o usuario quer projetar. |
| 168 | `int(dias_futuros or "30")` | Se o usuario apertar Enter, usa 30 dias. |
| 169 | `preco_futuro = ...` | Aplica a taxa diaria do historico ao preco previsto pelo modelo. |

Formula usada:

```text
preco_futuro = preco_previsto * (1 + taxa_diaria) ^ dias_futuros
```

Fala importante:

> A quantidade de dias nao e fixa. O usuario pode digitar 30, 60 ou qualquer outro valor.

## Linhas 172 a 192 - Resultados no terminal

| Linha | Codigo | Explicacao |
|---|---|---|
| 172 a 174 | Comentarios | Separam a parte dos resultados. |
| 175 | `mae = mean_absolute_error(...)` | Calcula o erro medio absoluto do modelo. |
| 176 | `r2 = r2_score(...)` | Calcula o R2, que mede o quanto o modelo explica os dados. |
| 178 | `print("\nResumo do modelo")` | Mostra o titulo do resumo. |
| 179 | `print("----------------")` | Mostra uma linha visual. |
| 180 | `Celulares usados...` | Mostra quantos celulares foram usados no treinamento. |
| 181 | `Media atual...` | Mostra a media de preco atual dos celulares da base. |
| 182 | `Erro medio absoluto...` | Mostra o erro medio do modelo em reais. |
| 183 | `R2...` | Mostra o R2 com tres casas decimais. |
| 184 | `print()` | Pula uma linha no terminal. |
| 185 | `Previsao do celular...` | Mostra o titulo da previsao individual. |
| 186 | `print("-----------------------------")` | Mostra outra linha visual. |
| 187 | `celular_exemplo.to_string(...)` | Mostra a tabela do celular escolhido. |
| 188 | `Preco estimado hoje...` | Mostra o preco estimado pela Regressao Linear. |
| 189 | `Preco projetado...` | Mostra o preco projetado para os dias escolhidos. |
| 190 | `Historico analisado...` | Mostra o periodo usado para calcular a tendencia. |
| 191 | `Celulares iguais comparados...` | Mostra quantos celulares foram comparados no historico. |
| 192 | `Variacao media diaria...` | Mostra a taxa media diaria encontrada. |

## Linhas 195 a 219 - Grafico

| Linha | Codigo | Explicacao |
|---|---|---|
| 195 a 197 | Comentarios | Separam a parte do grafico. |
| 198 | `Path("reports").mkdir(...)` | Cria a pasta `reports` se ela nao existir. |
| 199 | `plt.figure(figsize=(8, 6))` | Cria uma figura de tamanho 8 por 6. |
| 200 | `plt.scatter(...)` | Desenha os pontos do grafico: preco real contra preco previsto. |
| 201 | `menor_preco = ...` | Calcula o menor valor do grafico. |
| 202 | `maior_preco = ...` | Calcula o maior valor do grafico. |
| 203 a 209 | `plt.plot(...)` | Desenha a linha vermelha de previsao ideal. |
| 206 | `color="red"` | Define a cor vermelha da linha. |
| 207 | `linestyle="--"` | Define a linha tracejada. |
| 208 | `label="Previsao ideal"` | Define o nome que aparece na legenda. |
| 210 | `plt.title(...)` | Define o titulo do grafico. |
| 211 | `plt.xlabel(...)` | Define o nome do eixo X. |
| 212 | `plt.ylabel(...)` | Define o nome do eixo Y. |
| 213 | `plt.legend()` | Mostra a legenda. |
| 214 | `plt.grid(...)` | Mostra a grade do grafico. |
| 215 | `plt.tight_layout()` | Ajusta o espacamento do grafico. |
| 216 | `plt.savefig(...)` | Salva o grafico em arquivo PNG. |
| 218 | `if MOSTRAR_GRAFICO:` | Verifica se o grafico deve aparecer na tela. |
| 219 | `plt.show()` | Mostra o grafico na tela. |

Fala sobre a linha vermelha:

> A linha vermelha mostra a previsao ideal. Se um ponto fica em cima dessa linha, significa que o preco previsto foi igual ao preco real. Quanto mais perto da linha, melhor o modelo acertou.

---

# 5. Arquivos CSV

## `data/celulares_kabum.csv`

Esse arquivo guarda a coleta mais recente.

Colunas:

| Coluna | Explicacao |
|---|---|
| `codigo` | Codigo unico do produto. |
| `titulo` | Nome do celular no site. |
| `marca` | Marca identificada. |
| `ram_gb` | Memoria RAM em GB. |
| `armazenamento_gb` | Armazenamento em GB. |
| `camera_mp` | Camera principal em megapixels. |
| `preco` | Preco atual do produto. |
| `data_coleta_dia` | Data em que o produto foi coletado. |

## `data/historico_precos_celulares.csv`

Esse arquivo acumula os precos ao longo dos dias.

Ele e importante porque permite comparar o mesmo celular em datas diferentes.

Fala simples:

> O historico e o que permite estimar a tendencia futura. Sem historico, o projeto ate poderia prever preco atual, mas nao teria base real para projetar 30 ou 60 dias.

---

# 6. Perguntas que o professor pode fazer

## De onde vem os dados?

Os dados vem de paginas publicas da KaBuM. O script acessa a pagina de busca e le o JSON que contem os produtos exibidos.

## O projeto usa dados ficticios?

Nao. Os dados principais vem da coleta feita no site. Os valores padrao do `.env` so sao usados se o usuario escolher uma combinacao que nao existe na base.

## Por que usar `.env`?

Para organizar configuracoes sem alterar o codigo. Assim e possivel mudar termos de busca, quantidade de paginas, caminhos dos arquivos e valores padrao.

## Por que usar Regressao Linear?

Porque e um modelo simples, facil de explicar e adequado para mostrar relacao entre variaveis numericas e o preco.

## Por que a marca precisa de `OneHotEncoder`?

Porque a marca e texto, e modelos matematicos trabalham com numeros. O `OneHotEncoder` transforma cada marca em uma representacao numerica.

## O que sao `x` e `y`?

`x` sao as caracteristicas usadas como entrada: marca, RAM, armazenamento e camera.

`y` e o valor que queremos prever: o preco.

## O que significa MAE?

MAE significa erro medio absoluto. Ele mostra, em media, quantos reais o modelo erra nas previsoes.

## O que significa R2?

R2 e uma metrica que indica o quanto o modelo consegue explicar os dados. Quanto mais perto de 1, melhor.

## Como o preco futuro e calculado?

Primeiro o modelo estima o preco atual do celular escolhido. Depois o codigo usa a variacao diaria calculada no historico para projetar esse preco para a quantidade de dias digitada.

## Por que comparar celulares pelo `codigo`?

Porque o codigo identifica o mesmo produto. Assim o sistema compara o preco do mesmo celular em datas diferentes.

## Por que o grafico tem uma linha vermelha?

A linha vermelha e a previsao ideal. Ela mostra onde os pontos ficariam se o modelo acertasse exatamente todos os precos.

---

# 7. Roteiro rapido para apresentar

Voce pode falar assim:

1. "Meu projeto tem o objetivo de prever preco de celulares usando Regressao Linear."
2. "Primeiro eu coletei dados de paginas publicas da KaBuM usando `requests`."
3. "Depois extraio marca, RAM, armazenamento, camera e preco usando funcoes simples e expressoes regulares."
4. "Os dados sao salvos em dois CSVs: um atual e outro historico."
5. "No modelo, a marca e transformada em numeros com `OneHotEncoder`."
6. "A Regressao Linear aprende a relacao entre as caracteristicas do celular e o preco."
7. "O usuario escolhe a marca e o armazenamento."
8. "A RAM e a camera sao preenchidas com os valores mais comuns encontrados na base para aquela escolha."
9. "O preco futuro usa a variacao real encontrada no historico."
10. "Por fim, o grafico mostra o preco real contra o preco previsto, e a linha vermelha representa a previsao ideal."

---

# 8. Comandos para testar

Ativar o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Coletar dados:

```powershell
python src\coletar_dados_1.py
```

Rodar a previsao:

```powershell
python src\regressao_linear_celulares.py
```

Exemplo de entrada:

```text
Samsung
256
30
```

Isso significa:

1. Marca: Samsung.
2. Armazenamento: 256GB.
3. Projecao: 30 dias no futuro.
