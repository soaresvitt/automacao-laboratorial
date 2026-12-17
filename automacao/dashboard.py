"""Geração do dashboard HTML.

Monta um único arquivo HTML autocontido (só precisa de internet para
carregar o Chart.js da CDN) com os cartões, os gráficos, a tabela de
estoque e a lista de alertas. O arquivo abre direto no navegador,
sem precisar de servidor.
"""

import json
from string import Template


def formatar_moeda(valor):
    """Formata um número como moeda brasileira: R$ 1.234,56."""
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_numero(valor):
    """Formata um número inteiro com separador de milhares: 15.898."""
    return f"{valor:,}".replace(",", ".")


# O HTML do painel. Os marcadores $nome são preenchidos com os valores
# calculados; o resto é HTML, CSS e JavaScript normais.
MODELO_HTML = Template("""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Painel de Automação Laboratorial</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  body { font-family: Arial, sans-serif; margin: 24px; background: #f4f6f8; color: #222; }
  h1 { margin-bottom: 4px; }
  .subtitulo { color: #666; margin-top: 0; }
  .aviso-dados { background: #fff3cd; border: 1px solid #e6c200; padding: 10px 14px; border-radius: 6px; }
  .cartoes { display: flex; flex-wrap: wrap; gap: 12px; margin: 20px 0; }
  .cartao { background: #fff; border-radius: 8px; padding: 16px; min-width: 180px; flex: 1; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
  .cartao .rotulo { color: #666; font-size: 14px; }
  .cartao .valor { font-size: 28px; font-weight: bold; margin-top: 4px; }
  .cartao .detalhe { color: #666; font-size: 13px; margin-top: 4px; }
  .bloco { background: #fff; border-radius: 8px; padding: 16px; margin-bottom: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
  table { border-collapse: collapse; width: 100%; }
  th, td { border-bottom: 1px solid #ddd; padding: 8px; text-align: left; }
  tr.critico { background: #fde8e8; }
  .etiqueta { font-weight: bold; padding: 2px 8px; border-radius: 4px; }
  .etiqueta.critico { background: #dc3545; color: #fff; }
  .etiqueta.atencao { background: #ffc107; color: #222; }
  .alerta { padding: 8px 0; border-bottom: 1px solid #eee; }
  .sem-alerta { color: #2e7d32; }
</style>
</head>
<body>
<h1>Painel de Automação Laboratorial</h1>
<p class="subtitulo">Dados de referência: $data_referencia &bull; Mês de custos: $mes_custo</p>
<p class="aviso-dados"><strong>Atenção:</strong> todos os dados deste painel são fictícios e servem apenas para demonstração. Nenhum dado real de laboratório foi usado.</p>

<div class="cartoes">
  <div class="cartao"><div class="rotulo">Exames processados</div><div class="valor">$total_exames</div><div class="detalhe">no período de 30 dias</div></div>
  <div class="cartao"><div class="rotulo">Média de exames por dia</div><div class="valor">$media_exames_dia</div><div class="detalhe">$total_atrasados laudos atrasados</div></div>
  <div class="cartao"><div class="rotulo">Tempo médio de laudo</div><div class="valor">$tempo_medio_laudo min</div><div class="detalhe">meta: $meta_laudo min</div></div>
  <div class="cartao"><div class="rotulo">Custo por exame</div><div class="valor">$custo_por_exame</div><div class="detalhe">mês de $mes_custo</div></div>
  <div class="cartao"><div class="rotulo">Custo do mês</div><div class="valor">$custo_mes_total</div><div class="detalhe">orçado: $custo_mes_orcado</div></div>
  <div class="cartao"><div class="rotulo">Insumos abaixo do mínimo</div><div class="valor">$insumos_criticos</div><div class="detalhe">de $total_insumos itens em estoque</div></div>
</div>

<div class="bloco">
  <h2>Alertas operacionais ($total_alertas)</h2>
  $lista_alertas
</div>

<div class="bloco">
  <h2>Exames por dia</h2>
  <canvas id="graficoExames"></canvas>
</div>

<div class="bloco">
  <h2>Custos do mês: orçado x realizado</h2>
  <canvas id="graficoCustos"></canvas>
</div>

<div class="bloco">
  <h2>Exames por setor</h2>
  <table>
    <tr><th>Setor</th><th>Exames</th><th>Participação</th></tr>
    $linhas_setores
  </table>
</div>

<div class="bloco">
  <h2>Estoque de insumos</h2>
  <table>
    <tr><th>Insumo</th><th>Estoque atual</th><th>Estoque mínimo</th><th>Consumo mensal</th><th>Custo unitário</th><th>Status</th></tr>
    $linhas_estoque
  </table>
</div>

<div class="bloco">
  <h2>Top 5 insumos por consumo mensal</h2>
  <table>
    <tr><th>Insumo</th><th>Consumo mensal</th><th>Custo mensal estimado</th></tr>
    $linhas_top_insumos
  </table>
</div>

<script>
new Chart(document.getElementById('graficoExames'), {
  type: 'line',
  data: {
    labels: $rotulos_dias,
    datasets: [{ label: 'Exames processados', data: $valores_dias, borderColor: '#1976d2', backgroundColor: 'rgba(25,118,210,0.1)', fill: true, tension: 0.2 }]
  },
  options: { responsive: true }
});
new Chart(document.getElementById('graficoCustos'), {
  type: 'bar',
  data: {
    labels: $rotulos_custos,
    datasets: [
      { label: 'Orçado', data: $valores_orcados, backgroundColor: '#90a4ae' },
      { label: 'Realizado', data: $valores_realizados, backgroundColor: '#1976d2' }
    ]
  },
  options: { responsive: true }
});
</script>
</body>
</html>
""")


def _linha_alerta(alerta):
    """Uma linha da lista de alertas, com a etiqueta do nível."""
    rotulo = "CRÍTICO" if alerta["nivel"] == "critico" else "ATENÇÃO"
    return (
        f'<div class="alerta"><span class="etiqueta {alerta["nivel"]}">{rotulo}</span> '
        f'{alerta["mensagem"]}</div>'
    )


def gerar_dashboard(indicadores, alertas, caminho_saida):
    """Monta o HTML com os indicadores e alertas e salva no caminho dado."""
    from automacao.alertas import LIMITES

    exames_dia = indicadores["exames_por_dia"]
    custo_mes = indicadores["custo_mes"]

    # Lista de alertas (ou mensagem de tudo certo, se não houver nenhum).
    if alertas:
        lista_alertas = "\n".join(_linha_alerta(alerta) for alerta in alertas)
    else:
        lista_alertas = '<p class="sem-alerta">Nenhum alerta ativo. Tudo dentro do esperado.</p>'

    # Linhas da tabela de exames por setor.
    linhas_setores = []
    for setor, total in sorted(
        indicadores["exames_por_setor"].items(), key=lambda item: item[1], reverse=True
    ):
        participacao = 100 * total / indicadores["total_exames"]
        linhas_setores.append(
            f"<tr><td>{setor}</td><td>{formatar_numero(total)}</td>"
            f"<td>{participacao:.1f}%</td></tr>"
        )

    # Linhas da tabela de estoque, com destaque para os itens críticos.
    linhas_estoque = []
    for item in indicadores["estoque"]:
        critico = item["estoque_atual"] < item["estoque_minimo"]
        classe = ' class="critico"' if critico else ""
        status = "Abaixo do mínimo" if critico else "OK"
        linhas_estoque.append(
            f"<tr{classe}><td>{item['insumo']}</td>"
            f"<td>{formatar_numero(item['estoque_atual'])} {item['unidade']}</td>"
            f"<td>{formatar_numero(item['estoque_minimo'])} {item['unidade']}</td>"
            f"<td>{formatar_numero(item['consumo_mensal'])} {item['unidade']}</td>"
            f"<td>{formatar_moeda(item['custo_unitario'])}</td>"
            f"<td>{status}</td></tr>"
        )

    # Linhas do top 5 de insumos por consumo.
    linhas_top = []
    for item in indicadores["top_insumos"]:
        custo_mensal = item["consumo_mensal"] * item["custo_unitario"]
        linhas_top.append(
            f"<tr><td>{item['insumo']}</td>"
            f"<td>{formatar_numero(item['consumo_mensal'])} {item['unidade']}</td>"
            f"<td>{formatar_moeda(custo_mensal)}</td></tr>"
        )

    html = MODELO_HTML.substitute({
        "data_referencia": indicadores["data_referencia"].strftime("%d/%m/%Y"),
        "mes_custo": indicadores["mes_custo"],
        "total_exames": formatar_numero(indicadores["total_exames"]),
        "media_exames_dia": f"{indicadores['media_exames_por_dia']:.0f}",
        "total_atrasados": indicadores["total_atrasados"],
        "tempo_medio_laudo": f"{indicadores['tempo_medio_laudo_min']:.0f}",
        "meta_laudo": LIMITES["meta_tempo_laudo_min"],
        "custo_por_exame": formatar_moeda(indicadores["custo_por_exame"]),
        "custo_mes_total": formatar_moeda(custo_mes["total_realizado"]),
        "custo_mes_orcado": formatar_moeda(custo_mes["total_orcado"]),
        "insumos_criticos": len(indicadores["insumos_abaixo_minimo"]),
        "total_insumos": len(indicadores["estoque"]),
        "total_alertas": len(alertas),
        "lista_alertas": lista_alertas,
        "linhas_setores": "\n".join(linhas_setores),
        "linhas_estoque": "\n".join(linhas_estoque),
        "linhas_top_insumos": "\n".join(linhas_top),
        "rotulos_dias": json.dumps([data.strftime("%d/%m") for data, _ in exames_dia]),
        "valores_dias": json.dumps([total for _, total in exames_dia]),
        "rotulos_custos": json.dumps(list(custo_mes["por_categoria"].keys())),
        "valores_orcados": json.dumps(
            [valores["orcado"] for valores in custo_mes["por_categoria"].values()]
        ),
        "valores_realizados": json.dumps(
            [valores["realizado"] for valores in custo_mes["por_categoria"].values()]
        ),
    })

    with open(caminho_saida, "w", encoding="utf-8") as arquivo:
        arquivo.write(html)
    return caminho_saida
