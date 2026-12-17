"""Testes dos indicadores.

Rode com:
    python tests/test_indicadores.py
"""

import os
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from automacao.indicadores import (
    calcular_indicadores,
    custo_do_mes,
    custo_por_exame,
    exames_por_dia,
    exames_por_setor,
    insumos_abaixo_minimo,
    media_exames_por_dia,
    tempo_medio_laudo,
    top_insumos_por_consumo,
    total_exames,
)

# Dados pequenos e fixos, para os resultados serem previsíveis.
EXAMES = [
    {"data": date(2026, 12, 1), "setor": "Hematologia", "exames_processados": 100,
     "tempo_medio_laudo_min": 60, "exames_atrasados": 1},
    {"data": date(2026, 12, 1), "setor": "Bioquímica", "exames_processados": 200,
     "tempo_medio_laudo_min": 120, "exames_atrasados": 2},
    {"data": date(2026, 12, 2), "setor": "Hematologia", "exames_processados": 100,
     "tempo_medio_laudo_min": 60, "exames_atrasados": 0},
]

ESTOQUE = [
    {"insumo": "Tubo A", "unidade": "un", "estoque_atual": 50,
     "estoque_minimo": 100, "consumo_mensal": 300, "custo_unitario": 1.0,
     "fornecedor": "Fornecedor 1"},
    {"insumo": "Tubo B", "unidade": "un", "estoque_atual": 500,
     "estoque_minimo": 100, "consumo_mensal": 100, "custo_unitario": 2.0,
     "fornecedor": "Fornecedor 1"},
    {"insumo": "Tubo C", "unidade": "un", "estoque_atual": 200,
     "estoque_minimo": 100, "consumo_mensal": 200, "custo_unitario": 3.0,
     "fornecedor": "Fornecedor 2"},
]

CUSTOS = [
    {"mes": "2026-12", "categoria": "Insumos", "valor_orcado": 1000.0,
     "valor_realizado": 1200.0},
    {"mes": "2026-12", "categoria": "Pessoal", "valor_orcado": 2000.0,
     "valor_realizado": 1900.0},
]


def test_total_exames():
    assert total_exames(EXAMES) == 400


def test_exames_por_dia():
    por_dia = exames_por_dia(EXAMES)
    assert por_dia == [(date(2026, 12, 1), 300), (date(2026, 12, 2), 100)]


def test_media_exames_por_dia():
    assert media_exames_por_dia(EXAMES) == 200


def test_exames_por_setor():
    assert exames_por_setor(EXAMES) == {"Hematologia": 200, "Bioquímica": 200}


def test_tempo_medio_laudo_ponderado():
    # (100*60 + 200*120 + 100*60) / 400 = 36000 / 400 = 90
    assert tempo_medio_laudo(EXAMES) == 90


def test_insumos_abaixo_minimo():
    criticos = insumos_abaixo_minimo(ESTOQUE)
    assert [item["insumo"] for item in criticos] == ["Tubo A"]


def test_top_insumos_por_consumo():
    top = top_insumos_por_consumo(ESTOQUE, quantidade=2)
    assert [item["insumo"] for item in top] == ["Tubo A", "Tubo C"]


def test_custo_do_mes():
    custo = custo_do_mes(CUSTOS, "2026-12")
    assert custo["total_orcado"] == 3000.0
    assert custo["total_realizado"] == 3100.0
    assert custo["por_categoria"]["Insumos"]["realizado"] == 1200.0


def test_custo_por_exame():
    assert custo_por_exame(3100.0, 400) == 7.75
    assert custo_por_exame(100.0, 0) == 0  # sem exames, não divide por zero


def test_calcular_indicadores_junta_tudo():
    dados = {"exames": EXAMES, "estoque": ESTOQUE, "custos": CUSTOS,
             "equipamentos": []}
    ind = calcular_indicadores(dados)
    assert ind["total_exames"] == 400
    assert ind["tempo_medio_laudo_min"] == 90
    assert ind["mes_custo"] == "2026-12"
    # Custo de dezembro (3100) dividido pelos exames de dezembro (400).
    assert ind["custo_por_exame"] == 7.75
    assert len(ind["insumos_abaixo_minimo"]) == 1


def _rodar_testes():
    testes = [(nome, funcao) for nome, funcao in sorted(globals().items())
              if nome.startswith("test_") and callable(funcao)]
    falhas = 0
    for nome, funcao in testes:
        try:
            funcao()
            print(f"OK: {nome}")
        except AssertionError as erro:
            falhas += 1
            print(f"FALHOU: {nome}: {erro}")
    print(f"\n{len(testes) - falhas}/{len(testes)} testes passaram.")
    if falhas:
        sys.exit(1)


if __name__ == "__main__":
    _rodar_testes()
