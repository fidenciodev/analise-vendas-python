"""Módulo principal de análise de vendas."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

MESES_PT = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",
}


@dataclass
class ResumoVendas:
    """Indicadores calculados a partir da base de vendas."""

    total_vendas: int
    faturamento: float
    produto_mais_vendido: str
    categoria_destaque: str
    melhor_mes: str
    melhor_loja: str
    ticket_medio: float


def carregar_dados(caminho: Path) -> pd.DataFrame:
    """Carrega a planilha de vendas e prepara colunas auxiliares."""
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    if caminho.suffix.lower() == ".csv":
        df = pd.read_csv(caminho, parse_dates=["Data"])
    else:
        df = pd.read_excel(caminho, parse_dates=["Data"])

    df = df.rename(columns=lambda col: col.strip())

    colunas_obrigatorias = {
        "Código Venda",
        "Data",
        "ID Loja",
        "Produto",
        "Quantidade",
        "Valor Unitário",
        "Valor Final",
    }
    faltando = colunas_obrigatorias - set(df.columns)
    if faltando:
        raise ValueError(f"Colunas ausentes na planilha: {', '.join(sorted(faltando))}")

    df["Categoria"] = df["Produto"].str.split().str[0]
    df["Mes"] = df["Data"].dt.month
    df["MesNome"] = df["Mes"].map(MESES_PT)

    return df


def calcular_resumo(df: pd.DataFrame) -> ResumoVendas:
    """Calcula os principais indicadores de vendas."""
    total_vendas = int(df["Código Venda"].nunique())
    faturamento = float(df["Valor Final"].sum())

    produto_mais_vendido = (
        df.groupby("Produto")["Quantidade"].sum().idxmax()
    )

    categoria_destaque = (
        df.groupby("Categoria")["Quantidade"].sum().idxmax()
    )

    mes_numero = df.groupby("Mes")["Valor Final"].sum().idxmax()
    melhor_mes = MESES_PT[int(mes_numero)]

    melhor_loja = (
        df.groupby("ID Loja")["Valor Final"].sum().idxmax()
    )

    ticket_medio = faturamento / total_vendas if total_vendas else 0.0

    return ResumoVendas(
        total_vendas=total_vendas,
        faturamento=faturamento,
        produto_mais_vendido=produto_mais_vendido,
        categoria_destaque=categoria_destaque,
        melhor_mes=melhor_mes,
        melhor_loja=melhor_loja,
        ticket_medio=ticket_medio,
    )


def formatar_moeda(valor: float) -> str:
    """Formata valores em reais no padrão brasileiro."""
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def exibir_resumo(resumo: ResumoVendas) -> None:
    """Imprime o painel de indicadores no terminal."""
    linha = "=" * 42
    print(f"\n{linha}")
    print("📊 ANÁLISE DE VENDAS")
    print(linha)
    print(f"\nTotal de vendas: {resumo.total_vendas:,}".replace(",", "."))
    print(f"Faturamento: {formatar_moeda(resumo.faturamento)}")
    print(f"\n🏆 Produto mais vendido:")
    print(f"   {resumo.produto_mais_vendido}")
    print(f"\n📦 Categoria em destaque:")
    print(f"   {resumo.categoria_destaque}")
    print(f"\n📅 Melhor mês:")
    print(f"   {resumo.melhor_mes}")
    print(f"\n🏪 Loja com melhor desempenho:")
    print(f"   {resumo.melhor_loja}")
    print(f"\n💰 Ticket médio:")
    print(f"   {formatar_moeda(resumo.ticket_medio)}")
    print(f"\n{linha}\n")


def gerar_graficos(df: pd.DataFrame, pasta_saida: Path) -> list[Path]:
    """Gera gráficos e salva na pasta de saída."""
    pasta_saida.mkdir(parents=True, exist_ok=True)
    arquivos: list[Path] = []

    plt.style.use("seaborn-v0_8-whitegrid")

    # 1. Top 10 produtos por quantidade
    fig, ax = plt.subplots(figsize=(10, 6))
    top_produtos = (
        df.groupby("Produto")["Quantidade"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )
    top_produtos.sort_values().plot(kind="barh", ax=ax, color="#2563eb")
    ax.set_title("Top 10 Produtos Mais Vendidos", fontsize=14, fontweight="bold")
    ax.set_xlabel("Quantidade vendida")
    ax.set_ylabel("")
    fig.tight_layout()
    caminho_produtos = pasta_saida / "top_produtos.png"
    fig.savefig(caminho_produtos, dpi=120)
    plt.close(fig)
    arquivos.append(caminho_produtos)

    # 2. Faturamento mensal
    fig, ax = plt.subplots(figsize=(10, 6))
    faturamento_mes = (
        df.groupby("MesNome")["Valor Final"]
        .sum()
        .reindex(MESES_PT.values())
        .dropna()
    )
    faturamento_mes.plot(kind="bar", ax=ax, color="#059669")
    ax.set_title("Faturamento por Mês", fontsize=14, fontweight="bold")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Faturamento (R$)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    caminho_mes = pasta_saida / "faturamento_mes.png"
    fig.savefig(caminho_mes, dpi=120)
    plt.close(fig)
    arquivos.append(caminho_mes)

    # 3. Distribuição por categoria
    fig, ax = plt.subplots(figsize=(8, 8))
    top_categorias = (
        df.groupby("Categoria")["Quantidade"]
        .sum()
        .sort_values(ascending=False)
        .head(8)
    )
    ax.pie(
        top_categorias,
        labels=top_categorias.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=plt.cm.Set3.colors,
    )
    ax.set_title("Participação das Categorias (Top 8)", fontsize=14, fontweight="bold")
    fig.tight_layout()
    caminho_categoria = pasta_saida / "categorias.png"
    fig.savefig(caminho_categoria, dpi=120)
    plt.close(fig)
    arquivos.append(caminho_categoria)

    # 4. Top 10 lojas
    fig, ax = plt.subplots(figsize=(10, 6))
    top_lojas = (
        df.groupby("ID Loja")["Valor Final"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )
    top_lojas.sort_values().plot(kind="barh", ax=ax, color="#dc2626")
    ax.set_title("Top 10 Lojas por Faturamento", fontsize=14, fontweight="bold")
    ax.set_xlabel("Faturamento (R$)")
    ax.set_ylabel("")
    fig.tight_layout()
    caminho_lojas = pasta_saida / "top_lojas.png"
    fig.savefig(caminho_lojas, dpi=120)
    plt.close(fig)
    arquivos.append(caminho_lojas)

    return arquivos


def executar_analise(caminho_dados: Path, pasta_graficos: Path) -> ResumoVendas:
    """Executa o fluxo completo: carregar, analisar, exibir e gerar gráficos."""
    df = carregar_dados(caminho_dados)
    resumo = calcular_resumo(df)
    exibir_resumo(resumo)

    arquivos = gerar_graficos(df, pasta_graficos)
    print("📈 Gráficos gerados:")
    for arquivo in arquivos:
        print(f"   • {arquivo}")

    return resumo
