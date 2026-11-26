# Data Pilot

Painel interativo de análise de vendas e assistente analítico conversacional desenvolvido em Python com Streamlit, Plotly, Pandas e integração com LLMs via OpenRouter (*tool calling*).

O agente responde perguntas em linguagem natural acionando diretamente funções determinísticas em Python para calcular métricas reais a partir da base tratada — evitando estimativas ou cálculos inventados pelo modelo.

## Funcionalidades

- **Tratamento de dados (`src/preprocess.py`):** limpeza, padronização de tipos e geração da base processada (`data_processed/sales_clean.csv`).
- **Métricas determinísticas (`src/metrics.py`):** cálculo de receita total, total de pedidos, ticket médio, clientes únicos, taxa de cancelamento, receita média por cidade, receita por canal, evolução mensal e ranking de cidades.
- **Dashboard interativo (`src/app.py`):** visualização de KPIs, gráficos dinâmicos com Plotly e filtros por categoria e canal de venda.
- **Assistente analítico (`src/llm.py`):** chat integrado que interpreta a pergunta do usuário, respeita os filtros ativos no painel e chama as ferramentas apropriadas via OpenRouter.

## Tecnologias Utilizadas

- **Python 3.12+**
- **Streamlit** (interface web e chat)
- **Pandas** (manipulação e análise de dados)
- **Plotly** (visualizações interativas)
- **OpenAI Python SDK + OpenRouter API** (orquestração de LLM com *tool calling*)
- **python-dotenv** (gerenciamento de variáveis de ambiente)

## Estrutura do Projeto


dio-bootcamp-data-pilot/
├── assets/                    # Prints da aplicação
│   ├── assets/01_painel_geral.jpg                
│   ├── assets/02_chat_analise_canais_venda.jpg              
│   ├── assets/03_graficos_filtros.jpg 
├── data/
│   └── sales.csv              # Base de vendas original
├── data_processed/
│   └── sales_clean.csv        # Base tratada gerada pelo pré-processamento
├── src/
│   ├── app.py                 # Aplicação Streamlit (dashboard + chat)
│   ├── llm.py                 # Integração com OpenRouter e definição das tools
│   ├── metrics.py             # Funções de cálculo de KPIs e agregações
│   └── preprocess.py          # Pipeline de limpeza e carga dos dados
├── .env.example               # Exemplo das variáveis de ambiente necessárias
├── .gitignore
├── main.py
├── pyproject.toml
├── rdesafio-instrucoes.md     # Explica o desafio do projeto 
└── README.md

## Arquitetura e Papel de Cada Arquivo
src/preprocess.py
Bibliotecas e recursos: pathlib (Path), unicodedata e pandas (pd).

Necessidade: bases brutas de vendas costumam ter nomes de colunas irregulares, acentos, variações de texto, datas em string ou nulos. Padronizar isso em um único módulo evita regras duplicadas ou divergentes.

Por que usar assim: resolve caminhos absolutos a partir da raiz do projeto (Path(__file__).resolve().parent.parent) para data/sales.csv e data_processed/sales_clean.csv, garantindo que painel e agente leiam a mesma base tratada independentemente do diretório atual.

src/metrics.py
Bibliotecas e recursos: typing (Optional) e pandas (pd).

Necessidade: modelos de linguagem não devem calcular somas, médias, percentuais ou rankings sozinhos, pois podem errar contas ou inventar valores.

Por que usar assim: centraliza cálculos determinísticos e auditáveis (receita total, pedidos concluídos, ticket médio, clientes únicos, taxa de cancelamento, receita por canal/mês e ranking de cidades), aplicando os filtros ativos com a mesma regra nos gráficos e nas tools.

src/llm.py
Bibliotecas e recursos: json, os, pathlib (Path), typing (Any, Callable, Optional), dotenv (load_dotenv), openai (OpenAI), pandas (pd) e from src import metrics.

Necessidade: conecta perguntas em linguagem natural no chat às funções Python reais sem enviar o dataset inteiro ao modelo nem delegar contas para a LLM.

Por que usar assim: lê OPENROUTER_API_KEY e OPENROUTER_MODEL via .env, configura o cliente OpenAI com base_url="https://openrouter.ai/api/v1", executa as funções mapeadas de src/metrics.py via tool calling e devolve os resultados exatos ao modelo.

src/app.py
Bibliotecas e recursos: pathlib (Path), sys, plotly.express (px), streamlit (st), from src import metrics, from src.llm import ask_data_pilot e from src.preprocess import load_clean_sales.

Necessidade: expõe os dados limpos, os indicadores e o assistente em uma interface interativa com filtros, gráficos e chat.

Por que usar assim: adiciona ROOT_DIR ao sys.path antes das importações internas, define st.set_page_config(..., layout="wide") no topo e separa a interface das regras de limpeza, cálculo e chamada ao modelo.

main.py
Bibliotecas e recursos: from src.preprocess import CLEAN_DATA_PATH, clean_sales_data, print, -> None e if __name__ == "__main__":.

Necessidade: permite rodar e conferir a limpeza da base pela linha de comando sem abrir o servidor do Streamlit.

Por que usar assim: chama clean_sales_data() diretamente, imprime o destino de CLEAN_DATA_PATH e o total de registros limpos, e protege a execução direta com if __name__ == "__main__":.

pyproject.toml
Bibliotecas e recursos: seção [project] (name, version, description, requires-python) e dependencies (pandas, streamlit, plotly, openai, python-dotenv).

Necessidade: concentra nome, versão, versão mínima do Python e dependências externas para reproduzir o ambiente com facilidade.

Por que usar assim: segue o padrão PEP 621 como fonte única de dependências do pacote datapilot, permitindo instalação limpa com pip install -e ..

.gitignore
Bibliotecas e recursos: regras para .env, ambientes virtuais (.venv/, venv/), bytecode (__pycache__/, *.pyc, *.py[cod]), artefatos de empacotamento (*.egg-info/, build/, dist/) e saídas locais opcionais (data_processed/).

Necessidade: evita subir chaves de API, ambientes virtuais pesados e arquivos temporários ou gerados para o GitHub.

Por que usar assim: mantém segredos fora do controle de versão e preserva o histórico limpo com código, configuração e documentação.

src/datapilot.egg-info/ (PKG-INFO, requires.txt, SOURCES.txt, dependency_links.txt, top_level.txt)
Bibliotecas e recursos: metadados gerados automaticamente pelo sistema de empacotamento/instalação (setuptools / pip) a partir do pyproject.toml e dos módulos em src/ (app, llm, metrics, preprocess).

Necessidade: fornecem ao ambiente Python e ao pip os metadados do pacote instalável, dependências resolvidas, lista de arquivos e módulos de topo.

Por que usar assim: são gerados automaticamente ao instalar o projeto no .venv — não devem ser editados manualmente nem versionados no GitHub (ficam ignorados via *.egg-info/).


## Como Executar Localmente
1. Clonar o repositório

git clone [https://github.com/seu-usuario/dio-bootcamp-data-pilot.git](https://github.com/seu-usuario/dio-bootcamp-data-pilot.git)
cd dio-bootcamp-data-pilot


2. Criar e ativar o ambiente virtual
No Windows (PowerShell):
python -m venv .venv
.\.venv\Scripts\Activate.ps1

No Linux/macOS:
python3 -m venv .venv
source .venv/bin/activate

3. Instalar as dependências
pip install -e .

4. Configurar as variáveis de ambiente
Copie o arquivo .env.example para .env na raiz do projeto e preencha sua chave da API do OpenRouter e um modelo de chat com suporte a Tools (tool calling):
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=id_do_modelo_de_chat_com_tools

5. Executar a aplicação
python -m streamlit run src/app.py --server.address localhost


6. Configurar o arquivo .env
O projeto usa python-dotenv para ler variáveis de ambiente sem expor chaves no código. O arquivo .env está no .gitignore e não deve ir para o GitHub; use o .env.example como modelo.

Crie o arquivo .env na raiz do projeto copiando o .env.example:
Windows (PowerShell):
Copy-Item .env.example .env

Linux / macOS:
cp .env.example .env

Abra o .env e preencha suas credenciais e o modelo desejado no OpenRouter:
OPENROUTER_API_KEY=sua_chave_openrouter_aqui
OPENROUTER_MODEL=id_do_modelo_de_chat_com_tools

Dica: escolha um modelo de chat com suporte a tools (tool calling) no OpenRouter para que o assistente consiga acionar as funções de src/metrics.py corretamente.


7. Executar o pipeline e o painel
Atualizar/gerar a base limpa (data_processed/sales_clean.csv):
python main.py

Abrir o painel e o chat analítico no Streamlit:
python -m streamlit run src/app.py --server.address localhost

### Ferramentas do Agente (`TOOLS_SCHEMA` em `src/llm.py`)

O assistente consulta os dados por *tool calling* usando estas 9 funções (todas aceitam `categories` e `channels` opcionais como listas de strings):

- `get_total_revenue`: receita total de pedidos concluídos. *Ferramenta solicitada*
- `get_total_orders`: quantidade total de pedidos concluídos. *Ferramenta solicitada*
- `get_average_ticket`: ticket médio (receita média por pedido) de pedidos concluídos. *Ferramenta solicitada*
- `get_unique_customers`: total de clientes únicos em pedidos concluídos. *Ferramenta incluída*
- `get_cancellation_rate`: taxa de cancelamento (%) e quantidade de pedidos cancelados sobre o total. *Ferramenta solicitada*
- `get_average_revenue_by_city`: receita média por cidade em pedidos concluídos. *Ferramenta incluída*
- `get_revenue_by_channel`: receita total por canal de venda em pedidos concluídos. *Ferramenta incluída*
- `get_revenue_by_month`: evolução mensal (`year_month`) da receita em pedidos concluídos. *Ferramenta incluída*
- `get_top_cities_by_revenue`: ranking das cidades com maior receita em pedidos concluídos (aceita `top_n`, padrão `5`). *Ferramenta incluída*
-`get_sales_summary`: indicadores consolidados de vendas (receita total, pedidos concluídos, ticket médio, clientes únicos e taxa de cancelamento). *Ferramenta solicitada*


## Exemplos de Perguntas no Chat
"Qual foi a receita total e o ticket médio dos pedidos concluídos?"

"Qual canal de venda gerou maior receita?"

"Quais são as 5 cidades com maior faturamento?"

"Qual é a taxa de cancelamento atual?"

"Como foi a evolução da receita mês a mês?"

## Prints DataPilot

![Visão Geral Painel](assets/01_painel_geral.jpg)
![Consulta chatboot](assets/02_chat_analise_canais_venda.jpg)
![Visão Geral Painel com filtro aplicado](assets/03_graficos_filtros.jpg)



