# Automação de Processos Laboratoriais

Painel (dashboard) de automação laboratorial em Python, feito só com a
biblioteca padrão. Ele lê os dados de arquivos CSV, calcula indicadores
de produtividade, custos e estoque, gera alertas operacionais e monta um
dashboard HTML que abre direto no navegador.

> ⚠️ **Todos os dados deste projeto são fictícios.** Os arquivos CSV
> foram criados apenas para demonstração: nenhum dado real de
> laboratório, paciente, empresa ou equipamento foi usado.

## O que ele faz

- **Produtividade:** total de exames, média por dia, exames por dia e
  por setor, tempo médio de laudo e laudos atrasados
- **Custos:** custo total do mês (orçado x realizado), custo por exame
- **Estoque:** insumos abaixo do estoque mínimo e top 5 por consumo
- **Alertas:** estoque abaixo do mínimo, manutenção vencida ou a vencer
  em 7 dias, tempo médio de laudo acima da meta e custo acima do
  orçamento

## Como gerar o dashboard

Não há dependências para instalar — basta ter o Python 3.10 ou mais
recente:

```bash
python main.py
```

O dashboard é gerado em `saida/dashboard.html`. Abra o arquivo no
navegador (dois cliques): não precisa de servidor.

Para gerar em outro caminho:

```bash
python main.py --saida /caminho/para/painel.html
```

## Exemplo de saída

```
$ python main.py

Exames no período: 15.898
Média por dia: 530 exames
Tempo médio de laudo: 130 min
Custo por exame: R$ 6,45
Alertas: 7 (4 críticos)
Dashboard gerado em: saida/dashboard.html
```

## Como trocar os dados

Edite os arquivos CSV da pasta `dados/` e rode `python main.py` de novo.
O formato de cada arquivo:

- `dados/exames.csv` — uma linha por dia e setor:
  `data,setor,exames_processados,tempo_medio_laudo_min,exames_atrasados`
- `dados/estoque.csv` — um insumo por linha:
  `insumo,unidade,estoque_atual,estoque_minimo,consumo_mensal,custo_unitario,fornecedor`
- `dados/custos.csv` — uma categoria por mês:
  `mes,categoria,valor_orcado,valor_realizado`
- `dados/equipamentos.csv` — um equipamento por linha:
  `equipamento,ultima_manutencao,proxima_manutencao`

Os limites dos alertas (aviso de manutenção em 7 dias e meta de laudo
de 120 min) ficam no dicionário `LIMITES`, em
`automacao/alertas.py`, e podem ser ajustados sem mexer nas regras.

## Estrutura do projeto

```
automacao-laboratorial/
├── main.py                 # ponto de entrada: gera o dashboard
├── automacao/
│   ├── dados.py            # leitura dos CSVs
│   ├── indicadores.py      # produtividade, custos e estoque
│   ├── alertas.py          # regras de alerta com limites configuráveis
│   └── dashboard.py        # geração do HTML
├── dados/                  # CSVs com dados fictícios
│   ├── exames.csv          # 30 dias × 5 setores
│   ├── estoque.csv         # 15 insumos
│   ├── custos.csv          # 3 meses × 5 categorias
│   └── equipamentos.csv    # 5 equipamentos
├── tests/                  # testes com a biblioteca padrão
└── saida/                  # dashboard HTML gerado
```

## Testes

```bash
python tests/test_indicadores.py
python tests/test_alertas.py
```

## Tecnologias

Python 3.10+ (somente biblioteca padrão). O HTML gerado usa o
[Chart.js](https://www.chartjs.org/) via CDN para os gráficos.
