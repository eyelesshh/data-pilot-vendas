# Data Pilot

Painel de vendas em Python que também responde perguntas em português. Projeto do bootcamp Santander - Dados com Python e IA (DIO).

**O Python calcula, a IA só explica.** O modelo de linguagem escolhe qual função chamar, e o número da resposta vem do código.

![Painel de vendas](docs/painel.png)

## O que o app faz

- **Painel:** receita total, pedidos concluídos, ticket médio, clientes únicos, receita por cliente, taxa de cancelamento, receita por mês e as cinco cidades que mais vendem, com filtro por categoria.
- **Conversa:** perguntas em português sobre as vendas. Abaixo de cada resposta aparecem as funções usadas e o que elas calcularam, para conferir com o painel.

Conversa real com o modelo gratuito, com os mesmos números do painel:

![Pergunta respondida no chat](docs/conversa.png)

## De onde vêm os dados

A base é **fictícia**. O script `scripts/gerar_dados.py` cria `data/sales.csv` com 1.200 pedidos de 2025 e 25 linhas repetidas, datas em dois formatos e status escritos de várias formas, para que a limpeza tenha o que resolver.

O `src/preparo.py` converte as datas, padroniza o status, remove as repetidas e cria a coluna de receita. O resultado fica em `data/sales_clean.csv`, com `;` como separador e vírgula como decimal.

As métricas consideram só pedidos concluídos. A exceção é a taxa de cancelamento, que divide os cancelados pelo total de pedidos, incluindo os pendentes.

## Como rodar

1. Instale as dependências (Python 3.11 ou mais novo):

   ```
   pip install -r requirements.txt
   ```

2. Copie `.env.example` para `.env` e preencha `OPENROUTER_API_KEY` com a sua chave do [OpenRouter](https://openrouter.ai/keys). O painel funciona sem chave; só o chat precisa dela.

3. Abra o app:

   ```
   streamlit run app.py
   ```

Para rodar os testes: `python -m pytest`

O modelo padrão é o `openrouter/free`, gratuito e com limite de uso. Se ele falhar, o app avisa e basta tentar de novo.

## Ferramentas que o modelo pode chamar

| Ferramenta | O que responde |
|---|---|
| `receita_total` | Quanto a loja vendeu |
| `total_pedidos` | Quantos pedidos foram concluídos |
| `ticket_medio` | Valor médio por pedido |
| `clientes_unicos` | Quantos clientes compraram |
| `receita_por_cliente` | Receita média por cliente |
| `taxa_cancelamento` | Percentual de pedidos cancelados |
| `receita_por_mes` | Receita de cada mês |
| `top_cidades` | As cinco cidades com maior receita |

Todas aceitam três filtros opcionais: `categoria`, `inicio` e `fim`.

## Melhorias escolhidas

- **Métrica nova:** receita média por cliente
- **Gráfico novo:** cinco cidades que mais vendem
- **Intenção nova:** perguntas sobre um período, como "qual foi a receita de Moda no primeiro semestre de 2025?"

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `app.py` | Telas do Streamlit |
| `src/preparo.py` | Limpeza dos dados |
| `src/metricas.py` | Uma função por métrica, usada pelo painel e pelo chat |
| `src/ferramentas.py` | Descrição das ferramentas e execução |
| `src/agente.py` | Conversa com o modelo pelo OpenRouter |
| `scripts/` | Geração da base e dos prints |
| `tests/` | Testes da limpeza, das métricas e do agente, com respostas simuladas do modelo |

A cada mudança no código, o GitHub Actions roda os testes e atualiza os prints.
