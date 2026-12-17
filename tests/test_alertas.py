"""Testes das regras de alerta.

Rode com:
    python tests/test_alertas.py
"""

import os
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from automacao.alertas import (
    alerta_custo,
    alerta_estoque,
    alerta_manutencao,
    alerta_tempo_laudo,
    gerar_alertas,
)

REFERENCIA = date(2026, 12, 15)

ESTOQUE = [
    {"insumo": "Tubo A", "unidade": "un", "estoque_atual": 50,
     "estoque_minimo": 100, "consumo_mensal": 300, "custo_unitario": 1.0,
     "fornecedor": "Fornecedor 1"},
    {"insumo": "Tubo B", "unidade": "un", "estoque_atual": 500,
     "estoque_minimo": 100, "consumo_mensal": 100, "custo_unitario": 2.0,
     "fornecedor": "Fornecedor 1"},
]


def test_alerta_estoque_abaixo_do_minimo():
    alertas = alerta_estoque(ESTOQUE)
    assert len(alertas) == 1
    assert alertas[0]["nivel"] == "critico"
    assert "Tubo A" in alertas[0]["mensagem"]


def test_alerta_estoque_ok_nao_gera_alerta():
    assert alerta_estoque([ESTOQUE[1]]) == []


def test_alerta_manutencao_vencida_e_critico():
    equipamentos = [{"equipamento": "Analisador A",
                     "ultima_manutencao": date(2026, 6, 10),
                     "proxima_manutencao": date(2026, 12, 10)}]
    alertas = alerta_manutencao(equipamentos, REFERENCIA)
    assert len(alertas) == 1
    assert alertas[0]["nivel"] == "critico"
    assert "vencida" in alertas[0]["mensagem"]


def test_alerta_manutencao_a_vencer_em_7_dias_e_atencao():
    equipamentos = [{"equipamento": "Analisador B",
                     "ultima_manutencao": date(2026, 9, 1),
                     "proxima_manutencao": date(2026, 12, 20)}]
    alertas = alerta_manutencao(equipamentos, REFERENCIA)
    assert len(alertas) == 1
    assert alertas[0]["nivel"] == "atencao"


def test_alerta_manutencao_distante_nao_gera_alerta():
    equipamentos = [{"equipamento": "Centrifuga",
                     "ultima_manutencao": date(2026, 10, 5),
                     "proxima_manutencao": date(2027, 1, 5)}]
    assert alerta_manutencao(equipamentos, REFERENCIA) == []


def test_alerta_tempo_laudo_acima_da_meta():
    alertas = alerta_tempo_laudo(130)
    assert len(alertas) == 1
    assert alertas[0]["nivel"] == "atencao"


def test_alerta_tempo_laudo_dentro_da_meta():
    assert alerta_tempo_laudo(100) == []


def test_alerta_custo_acima_do_orcamento():
    custo = {"mes": "2026-12", "total_orcado": 3000.0, "total_realizado": 3100.0,
             "por_categoria": {}}
    alertas = alerta_custo(custo)
    assert len(alertas) == 1
    assert alertas[0]["nivel"] == "atencao"


def test_alerta_custo_dentro_do_orcamento():
    custo = {"mes": "2026-12", "total_orcado": 3000.0, "total_realizado": 2900.0,
             "por_categoria": {}}
    assert alerta_custo(custo) == []


def test_gerar_alertas_ordena_criticos_primeiro():
    dados = {
        "estoque": ESTOQUE,
        "equipamentos": [{"equipamento": "Analisador A",
                          "ultima_manutencao": date(2026, 6, 10),
                          "proxima_manutencao": date(2026, 12, 10)}],
        "exames": [],
        "custos": [],
    }
    indicadores = {"data_referencia": REFERENCIA,
                   "tempo_medio_laudo_min": 130,
                   "custo_mes": {"mes": "2026-12", "total_orcado": 3000.0,
                                 "total_realizado": 3100.0, "por_categoria": {}}}
    alertas = gerar_alertas(dados, indicadores)
    # 2 críticos (estoque + manutenção) e 2 de atenção (laudo + custo).
    assert len(alertas) == 4
    assert alertas[0]["nivel"] == "critico"
    assert alertas[1]["nivel"] == "critico"
    assert alertas[2]["nivel"] == "atencao"
    assert alertas[3]["nivel"] == "atencao"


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
