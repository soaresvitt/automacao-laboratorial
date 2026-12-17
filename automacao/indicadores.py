"""Cálculo dos indicadores do laboratório.

Tudo aqui é função pura: recebe os dados já lidos e devolve números,
sem tocar em arquivos. Isso deixa o código fácil de testar.
"""


def data_referencia(exames):
    """Última data presente nos exames: a referência do painel."""
    return max(linha["data"] for linha in exames)


def total_exames(exames):
    """Quantidade total de exames processados no período."""
    return sum(linha["exames_processados"] for linha in exames)


def exames_por_dia(exames):
    """Lista de (data, total de exames) ordenada por data."""
    por_dia = {}
    for linha in exames:
        por_dia[linha["data"]] = por_dia.get(linha["data"], 0) + linha["exames_processados"]
    return sorted(por_dia.items())


def media_exames_por_dia(exames):
    """Média de exames processados por dia."""
    por_dia = exames_por_dia(exames)
    if not por_dia:
        return 0
    return total_exames(exames) / len(por_dia)


def exames_por_setor(exames):
    """Dicionário setor -> total de exames no período."""
    por_setor = {}
    for linha in exames:
        por_setor[linha["setor"]] = por_setor.get(linha["setor"], 0) + linha["exames_processados"]
    return por_setor


def tempo_medio_laudo(exames):
    """Tempo médio de laudo em minutos, ponderado pela quantidade de exames.

    A média ponderada evita que um setor com poucos exames pese tanto
    quanto um setor com muitos exames.
    """
    total = total_exames(exames)
    if total == 0:
        return 0
    soma_ponderada = sum(
        linha["exames_processados"] * linha["tempo_medio_laudo_min"]
        for linha in exames
    )
    return soma_ponderada / total


def total_atrasados(exames):
    """Quantidade de exames com laudo atrasado no período."""
    return sum(linha["exames_atrasados"] for linha in exames)


def ultimo_mes(custos):
    """O mês mais recente presente nos custos (formato "AAAA-MM")."""
    return max(linha["mes"] for linha in custos)


def custo_do_mes(custos, mes):
    """Totais orçado e realizado de um mês, por categoria e no total."""
    por_categoria = {}
    total_orcado = 0.0
    total_realizado = 0.0
    for linha in custos:
        if linha["mes"] != mes:
            continue
        por_categoria[linha["categoria"]] = {
            "orcado": linha["valor_orcado"],
            "realizado": linha["valor_realizado"],
        }
        total_orcado += linha["valor_orcado"]
        total_realizado += linha["valor_realizado"]
    return {
        "mes": mes,
        "por_categoria": por_categoria,
        "total_orcado": total_orcado,
        "total_realizado": total_realizado,
    }


def exames_no_mes(exames, mes):
    """Total de exames processados em um mês ("AAAA-MM")."""
    return sum(
        linha["exames_processados"]
        for linha in exames
        if linha["data"].strftime("%Y-%m") == mes
    )


def custo_por_exame(custo_total, quantidade_exames):
    """Custo médio por exame: custo total do mês dividido pelos exames do mês."""
    if quantidade_exames == 0:
        return 0
    return custo_total / quantidade_exames


def insumos_abaixo_minimo(estoque):
    """Itens cujo estoque atual está abaixo do estoque mínimo."""
    return [item for item in estoque if item["estoque_atual"] < item["estoque_minimo"]]


def top_insumos_por_consumo(estoque, quantidade=5):
    """Os insumos de maior consumo mensal, do maior para o menor."""
    ordenados = sorted(estoque, key=lambda item: item["consumo_mensal"], reverse=True)
    return ordenados[:quantidade]


def calcular_indicadores(dados):
    """Calcula todos os indicadores de uma vez e devolve um dicionário.

    É o que o dashboard usa para montar os cartões, os gráficos e a tabela.
    """
    exames = dados["exames"]
    estoque = dados["estoque"]
    custos = dados["custos"]

    mes = ultimo_mes(custos)
    custo_mes = custo_do_mes(custos, mes)
    exames_mes = exames_no_mes(exames, mes)

    return {
        "data_referencia": data_referencia(exames),
        "total_exames": total_exames(exames),
        "media_exames_por_dia": media_exames_por_dia(exames),
        "exames_por_dia": exames_por_dia(exames),
        "exames_por_setor": exames_por_setor(exames),
        "tempo_medio_laudo_min": tempo_medio_laudo(exames),
        "total_atrasados": total_atrasados(exames),
        "mes_custo": mes,
        "custo_mes": custo_mes,
        "custo_por_exame": custo_por_exame(custo_mes["total_realizado"], exames_mes),
        "insumos_abaixo_minimo": insumos_abaixo_minimo(estoque),
        "top_insumos": top_insumos_por_consumo(estoque),
        "estoque": estoque,
    }
