# Damas com IA — Busca Gulosa, Minimax com poda α-β e MCTS

Projeto da disciplina **Introdução à Inteligência Artificial (IMD3001)** — IMD/UFRN.

Agente de IA que joga **Damas (regras brasileiras)** contra um humano ou contra outra IA, com três algoritmos intercambiáveis:

| Algoritmo | Ideia | Pontos fortes | Limitações |
|---|---|---|---|
| **Aleatório** | Escolhe um lance aleatório dentre os possíveis |
| **Busca Gulosa** | Escolhe o lance cujo estado resultante tem a melhor heurística (horizonte de 1 lance) | Instantâneo | Míope: não antecipa a resposta do adversário |
| **Minimax + poda α-β** | Busca adversarial de profundidade fixa, com ordenação de lances | Ótimo dentro do horizonte; rápido com a poda | Qualidade depende da heurística e da profundidade |
| **MCTS (UCT)** | Constrói uma árvore por simulações aleatórias (rollouts) | Não exige heurística refinada; "anytime" | Rollouts aleatórios são ruidosos; precisa de muitas iterações |

## Como executar

```bash
# Rodar no terminal
python3 -m pytest -v #executar na pasta backend para executar todos os arquivos de teste/
python3 play_match.py #executar na pasta backend para controlar os dois jogadores/
python3 play_match_random.py #executar na pasta backed para jogar contra o agente random

python3 -m http.server 5500 #executar na pasta frontend/ para criar um servidor local na porta 5500

http://localhost:5500 #abra no navegador

uvicorn src.api.main:app --reload #executar na pasta backend/ para executar o servidor

localhost:8000/docs #pra ver e testar os endpoints 

python3 -m benchmarks.time_per_move # executar na pasta backend/
python3 -m benchmarks.tempo_por_jogada # executar na pasta backend/ gera os gráficos
python3 -m benchmarks.memoria_por_jogada # executar na pasta backend/ gera os gráficos

python3 -m benchmarks.tournament # executar na pasta backend/
python3 -m benchmarks.resumo_torneio # executar na pasta backend/ gera os gráficos 
python3 -m benchmarks.confrontos_diretos # executar na pasta backend/ gera os gráficos

```
## Estrutura do repositório

```
.
├── backend/
│   ├── benchmarks/
│   │   ├── confrontos_diretos.py
│   │   ├── memoria_por_jogada.py
│   │   ├── resumo_torneio.py
│   │   ├── tempo_por_jogada.py
│   │   ├── time_per_move.py
│   │   └── tournament.py
│   │
│   ├── src/
│   │   ├── agents/
│   │   │   ├── base_agent.py
│   │   │   ├── greedy_agent.py
│   │   │   ├── heuristics.py
│   │   │   ├── mcts_agent.py
│   │   │   ├── mcts_node.py
│   │   │   └── random_agent.py
│   │   │
│   │   ├── api/
│   │   │   └── main.py
│   │   │
│   │   └── game/
│   │       ├── board.py
│   │       ├── game.py
│   │       └── rules.py
│   │
│   ├── tests/
│   │   ├── test_agents.py
│   │   ├── test_game.py
│   │   └── test_rules.py
│   │
│   ├── play_match.py
│   ├── play_match_random.py
│   └── requirements.txt
│
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── game.js
│   └── index.html
│
├── LICENSE
└── README.md
```
## Modelagem PEAS e arquitetura do agente

| | |
|---|---|
| **P**erformance | Vencer a partida; secundariamente, material (peças e reis) e eficiência (nós expandidos, tempo por lance) |
| **E**nvironment | Tabuleiro 8×8 das Damas brasileiras. Totalmente observável, determinístico, sequencial, estático entre lances, discreto, **multiagente competitivo de soma zero** |
| **A**ctuators | Mover uma peça ou executar uma sequência de capturas (um lance completo) |
| **S**ensors | Leitura completa do tabuleiro e de quem joga (`estado`) |

**Arquitetura:** agente **baseado em utilidade com busca**. O estado é `(tabuleiro, jogador_da_vez, meios_lances_sem_progresso)`; o conjunto de ações vem de `movimentos_legais`; o modelo de transição é `aplicar_movimento`; a utilidade é `avaliar` (heurística) ou o resultado do jogo. Cada algoritmo é uma política diferente sobre esse mesmo modelo.

### Regras implementadas (Damas brasileiras)

* Peça comum anda 1 casa na diagonal para frente; **dama (rei) anda qualquer distância**.
* **Captura obrigatória**, para frente e para trás, inclusive por peças comuns; dama captura à distância.
* **Lei da maioria:** deve-se executar a sequência que captura mais peças.
* Peças capturadas só saem ao fim do lance e não podem ser capturadas duas vezes na mesma sequência.
* Uma peça comum só vira dama se **terminar** o lance na última fileira.
* **Empate:** 20 lances de cada lado só com damas e sem capturas. Perde quem não tem lance legal.

### Heurística (`heuristics.py`)

Soma, para cada peça, material (homem = 100, dama = 320) + bônus de avanço, controle do centro e guarda da fileira de fundo − penalidade de borda. A avaliação é a diferença entre minhas peças e as do adversário.

### Detalhes dos algoritmos

* **Guloso:** gera os sucessores, avalia cada um com `avaliar` e escolhe o melhor (vitória imediata tem prioridade); empates são sorteados.
* **Minimax α-β:** profundidade em meios-lances; ordenação de lances pela heurística (melhora muito as podas); vitórias mais rápidas valem mais. `usar_poda=false` dá o minimax puro, útil para comparar nós expandidos.
* **MCTS:** UCT (`c` configurável), expansão de um filho por iteração, rollout aleatório com limite de passos (se truncar, a heurística é convertida em probabilidade via `tanh`); joga o filho mais visitado. A árvore é um dicionário de listas paralelas (sem classes).

---

## Métricas de desempenho

Colocar os gráficos tempo_por_jogada.png e memoria_media.png

Cada decisão registra: **nós expandidos**, **podas α-β**, **tempo**, **valor do lance**, **profundidade** e, no MCTS, **iterações**.

### Efeito da poda α-β (posição de meio de jogo, mesmo valor de saída nos dois casos)

| Profundidade | Nós (minimax puro) | Nós (α-β + ordenação) | Redução |
|---|---|---|---|
| 3 | 92 | 32 | 65,2 % |
| 4 | 434 | 59 | 86,4 % |
| 5 | 2.158 | 223 | 89,7 % |
| 6 | 10.544 | 625 | 94,1 % |

### Confrontos

Colocar os gráficos torneio_resumo.png e confrontos_diretos.png

## Referências

1. Stuart Russell e Peter Norvig. *Artificial Intelligence: A Modern Approach*, 4ª ed. US. https://aima.cs.berkeley.edu/
2. UC Berkeley. *CS188: Introduction to Artificial Intelligence*. https://inst.eecs.berkeley.edu/~cs188/
3. Kocsis, L.; Szepesvári, C. *Bandit based Monte-Carlo Planning* (UCT), ECML 2006.
