# 📊 Analisador de Vendas

Projeto de Python para análise de dados de vendas com **pandas** e **matplotlib**.

## O que o projeto faz

- Calcula indicadores principais (total de vendas, faturamento, ticket médio)
- Identifica produto, categoria, mês e loja com melhor desempenho
- Gera 4 gráficos automaticamente na pasta `graficos/`

## Estrutura

```
Meu Projeto py/
├── main.py              # Executa a análise
├── requirements.txt     # Dependências
├── dados/
│   └── vendas.xlsx      # Base de vendas
├── src/
│   └── analisador.py    # Lógica de análise e gráficos
└── graficos/            # PNGs gerados
```

## Como usar

1. Instale as dependências:

```bash
pip install -r requirements.txt
```

2. Execute:

```bash
python main.py
```

## Formato esperado da planilha

| Coluna         | Descrição              |
|----------------|------------------------|
| Código Venda   | ID único da venda      |
| Data           | Data da venda          |
| ID Loja        | Nome ou código da loja |
| Produto        | Nome do produto        |
| Quantidade     | Itens vendidos         |
| Valor Unitário | Preço unitário         |
| Valor Final    | Valor total da linha   |

> A **categoria** é extraída automaticamente da primeira palavra do nome do produto (ex.: "Camisa Liso" → Camisa).

## Gráficos gerados

1. `top_produtos.png` — Top 10 produtos por quantidade
2. `faturamento_mes.png` — Faturamento mensal
3. `categorias.png` — Participação das categorias
4. `top_lojas.png` — Top 10 lojas por faturamento
