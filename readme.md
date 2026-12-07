# Damas com IA — Busca Gulosa, Minimax com poda α-β e MCTS

Projeto da disciplina **Introdução à Inteligência Artificial (IMD3001)** — IMD/UFRN.

Agente de IA que joga **Damas (regras brasileiras)** contra um humano ou contra outra IA, com três algoritmos intercambiáveis:

| Algoritmo             | Ideia                                                                  | Pontos fortes                                             | Limitações                                              |
| --------------------- | ---------------------------------------------------------------------- | --------------------------------------------------------- | ------------------------------------------------------- |
| Busca Gulosa (Greedy) | Escolhe a jogada com melhor avaliação heurística imediata.             | Rápida e simples de implementar.                          | Não considera consequências de longo prazo.             |
| Minimax com poda α-β  | Explora uma árvore de jogadas considerando as respostas do adversário. | Planejamento estratégico e redução de estados explorados. | Custo computacional cresce com a profundidade.          |
| MCTS                  | Utiliza simulações para estimar a qualidade das jogadas.               | Não depende de uma árvore de busca com profundidade fixa. | Pode exigir muitas simulações e tempo de processamento. |

## Como executar

**ATENÇÃO!!:** Todos os comandos abaixo que antecedem os testes de benchmark assumem que o usuário está tentando executá-los por meio do terminal, na pasta raiz do projeto. Assegure-se de estar nela antes de prosseguir com a execução.

Antes de rodar o programa, é essencial possuir um ambiente com todas as dependências necessárias. Para isso, execute os comandos a seguir usando um gerenciador de pacotes, como o [Conda](https://docs.conda.io/projects/conda/en/latest/user-guide/install/index.html):

### Instalação de dependências

```bash
conda env create -f environment.yml
conda activate damas_ia_env
conda list #OPCIONAL: FastAPI e Uvicorn são essenciais para o programa funcionar de maneira correta. Caso listados, siga para o próximo passo.
```

### Inicialização do backend e frontend:

```bash
python3 Damas.py
http://localhost:5500 #abra no navegador
```

### Testes automatizados e partidas:

```bash
python3 -m pytest -v #executar todos os arquivos de teste
python3 play_match.py #controlar os dois jogadores
python3 play_match_random.py #jogar contra o agente random
```

### Benchmarks e criação dos gráficos (executar na pasta backend/)

```bash
cd backend/
python3 -m benchmarks.time_per_move
python3 -m benchmarks.tempo_por_jogada #gera os gráficos
python3 -m benchmarks.memoria_por_jogada #gera os gráficos

python3 -m benchmarks.tournament
python3 -m benchmarks.resumo_torneio #gera os gráficos
python3 -m benchmarks.confrontos_diretos #gera os gráficos
```

## Estrutura do repositório

```
.
├── backend
│   ├── benchmarks
│   │   ├── confrontos_diretos.py
│   │   ├── __init__.py
│   │   ├── memoria_por_jogada.py
│   │   ├── resumo_torneio.py
│   │   ├── tempo_por_jogada.py
│   │   ├── time_per_move.py
│   │   └── tournament.py
│   ├── play_match.py
│   ├── play_match_random.py
│   ├── src
│   │   ├── agents
│   │   │   ├── base_agent.py
│   │   │   ├── greedy_agent.py
│   │   │   ├── heuristics.py
│   │   │   ├── __init__.py
│   │   │   ├── mcts_agent.py
│   │   │   ├── mcts_node.py
│   │   │   ├── minimax_agent.py
│   │   │   └── random_agent.py
│   │   ├── api
│   │   │   ├── __init__.py
│   │   │   └── main.py
│   │   ├── arena.py
│   │   ├── game
│   │   │   ├── board.py
│   │   │   ├── game.py
│   │   │   ├── __init__.py
│   │   │   └── rules.py
│   │   └── __init__.py
│   └── tests
│       ├── test_agents.py
│       ├── test_game.py
│       └── test_rules.py
├── Damas.py
├── environment.yml
├── frontend
│   ├── css
│   │   └── style.css
│   ├── index.html
│   └── js
│       └── game.js
├── LICENSE
└── readme.md

```

## Modelagem PEAS e arquitetura do agente

|                 |                                                                                                                                                                   |
| --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **P**erformance | Vencer a partida; secundariamente, material (peças e reis) e eficiência (nós expandidos, tempo por lance)                                                         |
| **E**nvironment | Jogo de Damas brasileiras em um tabuleiro 8×8. Ambiente totalmente observável, determinístico, sequencial, discreto e multiagente competitivo, com dois jogadores de objetivos opostos. |
| **A**ctuators   | Executar movimentos legais de peças, incluindo movimentos simples, capturas múltiplas e movimentos de damas, por meio de game.play_move(move).|
| **S**ensors     | Consultar o estado da partida por meio de game.board, game.current_player, game.get_legal_moves() e das informações de término e resultado da partida.|

**Arquitetura:** agente baseado em utilidade com busca. O estado é representado pela instância de `CheckersGame`, que contém o tabuleiro (board), o jogador atual (current_player), o histórico e as informações sobre o andamento da partida. O conjunto de ações é obtido por meio de `game.get_legal_moves()`, enquanto as transições de estado são realizadas por `game.play_move(move)`. A avaliação dos estados é feita por funções heurísticas, como as utilizadas pelos agentes de busca, ou pelo resultado da partida, quando ela termina. Cada algoritmo implementa uma estratégia diferente de seleção de movimentos sobre a mesma estrutura de jogo.

### Regras implementadas (Damas brasileiras)

- Peça comum anda 1 casa na diagonal para frente; **dama (rei) anda qualquer distância**.
- **Captura obrigatória**, para frente e para trás, inclusive por peças comuns; dama captura à distância.
- **Lei da maioria:** deve-se executar a sequência que captura mais peças.
- Peças capturadas só saem ao fim do lance e não podem ser capturadas duas vezes na mesma sequência.
- Uma peça comum só vira dama se **terminar** o lance na última fileira.
- **Empate:** 20 lances de cada lado só com damas e sem capturas. Perde quem não tem lance legal.

### Heurística (`heuristics.py`)

1. Material: quantidade de peças e valorização das damas.
2. Progressão: recompensa peças comuns que avançam em direção à promoção.
3. Laterais: recompensa peças posicionadas nas colunas 0 e 7.
4. Controle central: recompensa peças nas linhas 3 e 4 e colunas 2 a 5.

### Detalhes dos algoritmos

- **Greedy:** avalia apenas os movimentos disponíveis na próxima jogada (uma camada de profundidade), escolhendo aquele que apresenta a melhor avaliação heurística imediata, sem considerar as respostas futuras do adversário.

- **Minimax com poda Alpha-Beta:** explora uma árvore de busca com profundidade fixa de 4 níveis (depth = 4), considerando as possíveis respostas do adversário e utilizando a poda Alpha-Beta para reduzir a quantidade de estados analisados.

- **MCTS (Monte Carlo Tree Search):** utiliza simulações de partidas para estimar a qualidade dos movimentos, construindo uma árvore de busca progressivamente e atualizando as estatísticas dos estados visitados.
- 
---

## Métricas de desempenho
![Tempo por jogada](assets/tempo_por_jogada.png)
![Memória média](assets/memoria_media.png)
### Confrontos
![Resultado do torneio](assets/torneio_resumo.png)
![Heatmap dos confrontos](assets/confrontos_diretos.png)

## Referências

1. Stuart Russell e Peter Norvig. _Artificial Intelligence: A Modern Approach_, 4ª ed. US. https://aima.cs.berkeley.edu/
2. UC Berkeley. _CS188: Introduction to Artificial Intelligence_. https://inst.eecs.berkeley.edu/~cs188/
3. Kocsis, L.; Szepesvári, C. _Bandit based Monte-Carlo Planning_ (UCT), ECML 2006.
