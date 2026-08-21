"""Ponto de entrada do Analisador de Vendas."""

import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

from src.analisador import executar_analise

BASE_DIR = Path(__file__).resolve().parent
CAMINHO_DADOS = BASE_DIR / "dados" / "vendas.xlsx"
PASTA_GRAFICOS = BASE_DIR / "graficos"


def main() -> None:
    print("Carregando dados... (pode levar alguns segundos)")
    executar_analise(CAMINHO_DADOS, PASTA_GRAFICOS)


if __name__ == "__main__":
    main()
