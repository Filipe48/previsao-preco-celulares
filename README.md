# Previsao de preco de celulares

Projeto simples de Machine Learning para prever o preco de celulares com:

- marca;
- memoria RAM;
- armazenamento;
- camera principal.

Os dados sao coletados em paginas publicas da KaBuM e salvos em CSV. O modelo usa Regressao Linear, seguindo uma estrutura parecida com os exemplos trabalhados em aula.

## Arquivos principais

```text
src/coletar_dados_1.py             # coleta os celulares e atualiza os CSVs
src/regressao_linear_celulares.py  # treina o modelo e projeta um preco futuro
data/celulares_kabum.csv           # coleta mais recente
data/historico_precos_celulares.csv # precos acumulados por data
.env                               # configuracoes simples
```

## Como executar

Ative o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Para coletar dados:

```powershell
python src\coletar_dados_1.py
```

Para executar a previsao:

```powershell
python src\regressao_linear_celulares.py
```

O segundo script pergunta a marca, o armazenamento e quantos dias deseja projetar. Para a apresentacao, o armazenamento mostrado comeca em `32GB`, evitando modelos antigos ou casos confusos de anuncios que misturam RAM e armazenamento. Exemplos:

```text
Samsung
256
30
```

## O que explicar na apresentacao

Para estudar a explicacao completa do projeto, veja:

```text
docs/EXPLICACAO_LINHA_POR_LINHA.md
```

### Coleta

1. O script le os termos de busca do `.env`.
2. A biblioteca `requests` acessa as paginas publicas da KaBuM.
3. O JSON presente na pagina retorna os produtos.
4. Expressoes regulares extraem RAM, armazenamento e camera.
5. Acessorios, tablets e celulares usados sao ignorados.
6. O arquivo `celulares_kabum.csv` guarda a coleta atual.
7. O arquivo `historico_precos_celulares.csv` guarda uma linha por celular por dia.

### Previsao

1. O `pandas` carrega o CSV atual.
2. A marca e transformada em numeros com `OneHotEncoder`.
3. A `LinearRegression` aprende a relacao entre as caracteristicas e o preco.
4. O historico compara os mesmos celulares na primeira e na ultima data.
5. A variacao media real do historico projeta o preco para a quantidade de dias digitada.
6. O usuario escolhe marca e armazenamento no terminal.
7. A RAM e a camera sao preenchidas automaticamente com os valores mais comuns dos celulares daquela marca e armazenamento.
8. O terminal mostra os resultados e o grafico compara preco real com preco previsto.
9. A linha vermelha do grafico representa a previsao ideal: quanto mais perto dela, melhor o modelo acertou.

## Observacao

A projecao futura usa dados reais coletados, mas ainda e uma estimativa. Quanto mais dias de historico existirem, melhor fica a base para analisar a tendencia.
