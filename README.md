# AP1 — Agentes Inteligentes e seu Ambiente

Simulador incremental do mundo do aspirador de pó (Russell & Norvig, 2013), desenvolvido para a
Atividade Prática 1 da disciplina, sob orientação do Prof. Guilherme Schardong.

- **Autor:** Gabriel — matrícula 202513215
- **Colega de dupla:** _[nome e matrícula a preencher]_
- **Instituição:** UFSM — Campus Cachoeira do Sul

## Requisitos

- Python 3.10 ou superior (usa `list[list[int]]`, `tuple[int, int] | None`, etc.)
- Nenhuma dependência externa — apenas biblioteca padrão

## Estrutura do projeto

```
.
├── main.py              # ponto de entrada / CLI
├── parser.py             # leitura do arquivo de configuração (fornecido pelo professor)
├── environment.py         # estado do mapa e execução das ações (Ambiente)
├── metrics_tracker.py     # medida de desempenho / relatório final
├── zig_zag_agent.py       # Agente do Problema 1 (varredura simples)
├── sensor_agent.py        # Agente do Problema 2 (sensores / SIGHT-RANGE)
├── advanced_agent.py      # Agente dos Problemas 3 e 4 (bateria, obstáculos, estocasticidade)
├── README.md
└── relatorio.pdf
```

Cada agente **estende** o anterior (`SensorAgent`/`AdvancedAgent` reaproveitam a mesma base),
conforme pedido no enunciado — não há quatro programas independentes.

## Como executar

```bash
python main.py <ARQUIVO-DE-CONFIGURACAO.txt> [AGENTE] [ESTRATEGIA]
```

- **`ARQUIVO-DE-CONFIGURACAO.txt`** (obrigatório): mapa + parâmetros, no formato aceito por
  `parser.py` (linhas com `0`/`1`/`9` para o mapa, mais linhas `CHAVE:valor`).
- **`AGENTE`** (opcional, padrão `auto`):
  - `zigzag` — Problema 1 (varredura em zigue-zague, sem sensores/bateria)
  - `sensor` — Problema 2 (exploração + limpeza guiadas por `SIGHT-RANGE`)
  - `advanced` — Problemas 3 e 4 (bateria, estação de recarga, obstáculos, estocasticidade)
  - `auto` — escolhe automaticamente o agente mais simples compatível com o arquivo de
    configuração informado (olha para `SIGHT-RANGE`, custos de carga, `POWER-STATION-LOC`,
    presença de obstáculos `9` e `CELL-DIRT-PROB`/`MAX-STEPS`)
- **`ESTRATEGIA`** (opcional, padrão `nearest`; ignorada pelo agente `zigzag`):
  - `nearest` — visita sempre a célula suja conhecida mais próxima
  - `order` — visita as células sujas na ordem em que foram encontradas
  - `coords` — visita as células sujas ordenadas por coordenadas `(linha, coluna)`

### Exemplos

```bash
# Problema 1 — varredura simples
python main.py mapa.txt zigzag

# Problema 2 — sensores, estratégia "mais próxima"
python main.py mapa.txt sensor nearest

# Problema 3/4 — bateria + obstáculos + estocasticidade, estratégia "por coordenadas"
python main.py mapa.txt advanced coords

# Deixa o programa escolher o agente pela configuração do arquivo
python main.py mapa.txt
```

### Formato do arquivo de configuração

```
00000000
00000000
11000010
01000000
00000110
01110000
00010001
00000000
START:0,0
SIGHT-RANGE:1
CHARGE-PER-MOVEMENT:0.2
CHARGE-PER-VACUUM:2.0
POWER-STATION-LOC:7,0
CELL-DIRT-PROB:0.02
RANDOM-SEED:42
MAX-STEPS:1000
```

Linhas contendo apenas `0`, `1` e `9` compõem o mapa (`0` = limpa, `1` = suja, `9` = obstáculo);
as demais opções (`CHAVE:valor`) são todas opcionais, com os padrões definidos em `parser.py`
(ex.: `START:0,0`, `SIGHT-RANGE:0`, `RANDOM-SEED:42`, bateria/estocasticidade desligadas por
padrão).

## Saída do programa

Ao final da execução, o simulador imprime:

```
Agente: <zigzag|sensor|advanced>
Estratégia: <nearest|order|coords>      # apenas para sensor/advanced
número de movimentos realizados: ...
número de ações de aspiração realizadas: ...
número de recargas efetuadas: ...
número total de ações: ...
quantidade de células inicialmente sujas: ...
quantidade de células efetivamente limpas: ...
quantidade de células sujas restantes: ...
carga restante na bateria: ...%
```

## Relatório

A descrição da arquitetura, das estratégias implementadas e a análise dos resultados estão em
[`relatorio.pdf`](relatorio.pdf).
