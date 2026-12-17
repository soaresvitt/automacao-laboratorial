"""Regras de alerta do laboratório.

Cada alerta é um dicionário com:
- "nivel": "critico" (precisa de ação agora) ou "atencao" (acompanhar)
- "tipo": o assunto do alerta (estoque, manutencao, laudo ou custo)
- "mensagem": texto curto explicando o problema

Os limites ficam no dicionário LIMITES e podem ser ajustados sem
mexer nas regras.
"""

# Limites configuráveis das regras de alerta.
LIMITES = {
    # Aviso de manutenção quando faltam até 7 dias para a próxima.
    "manutencao_aviso_dias": 7,
    # Meta de tempo médio de laudo, em minutos.
    "meta_tempo_laudo_min": 120,
}


def alerta_estoque(estoque):
    """Um alerta crítico para cada insumo abaixo do estoque mínimo."""
    alertas = []
    for item in estoque:
        if item["estoque_atual"] < item["estoque_minimo"]:
            alertas.append({
                "nivel": "critico",
                "tipo": "estoque",
                "mensagem": (
                    f"{item['insumo']}: estoque atual de "
                    f"{item['estoque_atual']} {item['unidade']} abaixo do "
                    f"mínimo de {item['estoque_minimo']} {item['unidade']}."
                ),
            })
    return alertas


def alerta_manutencao(equipamentos, data_referencia):
    """Alerta crítico para manutenção vencida e de atenção para a próxima.

    A manutenção vencida é crítica; a que vence em até 7 dias (limite
    configurável) é de atenção, para dar tempo de agendar.
    """
    alertas = []
    aviso_dias = LIMITES["manutencao_aviso_dias"]
    for equipamento in equipamentos:
        proxima = equipamento["proxima_manutencao"]
        dias = (proxima - data_referencia).days
        if dias < 0:
            alertas.append({
                "nivel": "critico",
                "tipo": "manutencao",
                "mensagem": (
                    f"{equipamento['equipamento']}: manutenção vencida em "
                    f"{proxima.strftime('%d/%m/%Y')} "
                    f"({-dias} dia(s) de atraso)."
                ),
            })
        elif dias <= aviso_dias:
            alertas.append({
                "nivel": "atencao",
                "tipo": "manutencao",
                "mensagem": (
                    f"{equipamento['equipamento']}: manutenção prevista para "
                    f"{proxima.strftime('%d/%m/%Y')} "
                    f"(faltam {dias} dia(s))."
                ),
            })
    return alertas


def alerta_tempo_laudo(tempo_medio_min):
    """Alerta de atenção quando o tempo médio de laudo passa da meta."""
    meta = LIMITES["meta_tempo_laudo_min"]
    if tempo_medio_min > meta:
        return [{
            "nivel": "atencao",
            "tipo": "laudo",
            "mensagem": (
                f"Tempo médio de laudo de {tempo_medio_min:.0f} min, "
                f"acima da meta de {meta} min."
            ),
        }]
    return []


def alerta_custo(custo_mes):
    """Alerta de atenção quando o custo do mês passa do orçamento."""
    realizado = custo_mes["total_realizado"]
    orcado = custo_mes["total_orcado"]
    if realizado > orcado:
        diferenca = realizado - orcado
        return [{
            "nivel": "atencao",
            "tipo": "custo",
            "mensagem": (
                f"Custo de {custo_mes['mes']} de R$ {realizado:,.2f}, "
                f"R$ {diferenca:,.2f} acima do orçamento de "
                f"R$ {orcado:,.2f}."
            ),
        }]
    return []


def gerar_alertas(dados, indicadores):
    """Roda todas as regras e devolve os alertas, críticos primeiro."""
    alertas = []
    alertas += alerta_estoque(dados["estoque"])
    alertas += alerta_manutencao(dados["equipamentos"], indicadores["data_referencia"])
    alertas += alerta_tempo_laudo(indicadores["tempo_medio_laudo_min"])
    alertas += alerta_custo(indicadores["custo_mes"])
    # Críticos primeiro, para aparecerem no topo da lista.
    ordem = {"critico": 0, "atencao": 1}
    return sorted(alertas, key=lambda alerta: ordem[alerta["nivel"]])
