"""Ponto de entrada da automação de processos laboratoriais.

Uso:
    python main.py
    python main.py --saida saida/dashboard.html

O programa lê os CSVs da pasta dados/, calcula os indicadores e os
alertas e gera o dashboard HTML. Todos os dados são fictícios.
"""

import argparse
from pathlib import Path

from automacao.alertas import gerar_alertas
from automacao.dados import carregar_tudo
from automacao.dashboard import formatar_moeda, formatar_numero, gerar_dashboard
from automacao.indicadores import calcular_indicadores


def main():
    parser = argparse.ArgumentParser(
        description="Gera o dashboard de automação laboratorial (dados fictícios)."
    )
    parser.add_argument(
        "--saida",
        default="saida/dashboard.html",
        help="caminho do arquivo HTML gerado (padrão: saida/dashboard.html)",
    )
    args = parser.parse_args()

    dados = carregar_tudo()
    indicadores = calcular_indicadores(dados)
    alertas = gerar_alertas(dados, indicadores)

    caminho_saida = Path(args.saida)
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    gerar_dashboard(indicadores, alertas, caminho_saida)

    criticos = sum(1 for alerta in alertas if alerta["nivel"] == "critico")
    print(f"Exames no período: {formatar_numero(indicadores['total_exames'])}")
    print(f"Média por dia: {indicadores['media_exames_por_dia']:.0f} exames")
    print(f"Tempo médio de laudo: {indicadores['tempo_medio_laudo_min']:.0f} min")
    print(f"Custo por exame: {formatar_moeda(indicadores['custo_por_exame'])}")
    print(f"Alertas: {len(alertas)} ({criticos} críticos)")
    print(f"Dashboard gerado em: {caminho_saida}")


if __name__ == "__main__":
    main()
