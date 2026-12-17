"""Leitura dos arquivos CSV com os dados do laboratório.

Todos os dados são fictícios e servem apenas para demonstração.
Cada função devolve uma lista de dicionários, com os números já
convertidos (int, float ou date) para facilitar os cálculos.
"""

import csv
from datetime import date
from pathlib import Path

# Pasta "dados/" fica ao lado deste pacote, na raiz do projeto.
PASTA_DADOS = Path(__file__).resolve().parent.parent / "dados"


def _ler_csv(nome_arquivo):
    """Lê um CSV da pasta de dados e devolve as linhas como dicionários."""
    caminho = PASTA_DADOS / nome_arquivo
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def ler_exames():
    """Lê dados/exames.csv.

    Cada linha é um dia de um setor, com a quantidade de exames
    processados, o tempo médio de laudo e os exames atrasados.
    """
    exames = []
    for linha in _ler_csv("exames.csv"):
        exames.append({
            "data": date.fromisoformat(linha["data"]),
            "setor": linha["setor"],
            "exames_processados": int(linha["exames_processados"]),
            "tempo_medio_laudo_min": int(linha["tempo_medio_laudo_min"]),
            "exames_atrasados": int(linha["exames_atrasados"]),
        })
    return exames


def ler_estoque():
    """Lê dados/estoque.csv, com um item de insumo por linha."""
    estoque = []
    for linha in _ler_csv("estoque.csv"):
        estoque.append({
            "insumo": linha["insumo"],
            "unidade": linha["unidade"],
            "estoque_atual": int(linha["estoque_atual"]),
            "estoque_minimo": int(linha["estoque_minimo"]),
            "consumo_mensal": int(linha["consumo_mensal"]),
            "custo_unitario": float(linha["custo_unitario"]),
            "fornecedor": linha["fornecedor"],
        })
    return estoque


def ler_custos():
    """Lê dados/custos.csv, com uma categoria por mês por linha."""
    custos = []
    for linha in _ler_csv("custos.csv"):
        custos.append({
            "mes": linha["mes"],  # formato "AAAA-MM"
            "categoria": linha["categoria"],
            "valor_orcado": float(linha["valor_orcado"]),
            "valor_realizado": float(linha["valor_realizado"]),
        })
    return custos


def ler_equipamentos():
    """Lê dados/equipamentos.csv, com um equipamento por linha."""
    equipamentos = []
    for linha in _ler_csv("equipamentos.csv"):
        equipamentos.append({
            "equipamento": linha["equipamento"],
            "ultima_manutencao": date.fromisoformat(linha["ultima_manutencao"]),
            "proxima_manutencao": date.fromisoformat(linha["proxima_manutencao"]),
        })
    return equipamentos


def carregar_tudo():
    """Carrega todos os arquivos de uma vez e devolve um dicionário."""
    return {
        "exames": ler_exames(),
        "estoque": ler_estoque(),
        "custos": ler_custos(),
        "equipamentos": ler_equipamentos(),
    }
