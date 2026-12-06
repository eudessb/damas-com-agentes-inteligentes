import csv
import random

from itertools import combinations
from pathlib import Path

from src.game.game import CheckersGame
from src.game.board import Board

from src.agents.random_agent import RandomAgent
from src.agents.greedy_agent import GreedyAgent
#from src.agents.minimax_agent import MinimaxAgent
from src.agents.mcts_agent import MCTSAgent

# ============================================================
# CONFIGURAÇÕES
# ============================================================

AGENTS = {
    "Random": RandomAgent,
    "Greedy": GreedyAgent,
    "MCTS": MCTSAgent,
    #"Minimax": MinimaxAgent,
}

GAMES_PER_MATCHUP = 10
MAX_PLIES = 300

RESULTS_DIR = Path(__file__).parent / "results"

INDIVIDUAL_FILE = RESULTS_DIR / "partidas_individuais.csv"
SUMMARY_FILE = RESULTS_DIR / "resumo_agentes.csv"
HEAD_TO_HEAD_FILE = RESULTS_DIR / "confrontos_diretos.csv"


# ============================================================
# EXECUÇÃO DE UMA PARTIDA
# ============================================================

def play_game(white_agent_name, black_agent_name):
    """
    Executa uma partida completa entre dois agentes.

    Retorna um dicionário com os dados da partida.
    """

    game = CheckersGame()

    # Cada partida recebe instâncias novas dos agentes.
    white_agent = AGENTS[white_agent_name]()
    black_agent = AGENTS[black_agent_name]()

    plies = 0

    while not game.is_over() and plies < MAX_PLIES:

        if game.current_player == Board.WHITE:
            current_agent = white_agent
            current_agent_name = white_agent_name

        else:
            current_agent = black_agent
            current_agent_name = black_agent_name

        legal_moves = game.get_legal_moves()

        if not legal_moves:
            raise RuntimeError(
                f"{current_agent_name} está sem movimentos legais, "
                "mas a partida continua marcada como ativa."
            )

        move = current_agent.choose_move(game)

        if move is None or move not in legal_moves:
            raise ValueError(
                f"{current_agent_name} retornou um movimento inválido."
            )

        game.play_move(move)
        plies += 1

    # --------------------------------------------------------
    # Determinação do resultado
    # --------------------------------------------------------

    if game.status == "draw":

        result = "empate"
        winner = "Empate"
        reason = game.draw_reason

    elif game.status == "finished":

        game_result = game.get_result()
        winner_value = game_result["winner"]

        if winner_value == Board.WHITE:
            winner = white_agent_name
            result = "vitoria_brancas"

        elif winner_value == Board.BLACK:
            winner = black_agent_name
            result = "vitoria_pretas"

        else:
            raise RuntimeError(
                "Partida finalizada sem vencedor ou empate identificado."
            )

        reason = None

    else:
        # O limite de jogadas foi atingido.
        # Não consideramos isso um empate.
        winner = None
        result = "limite_atingido"
        reason = "limite_maximo_de_jogadas"

    return {
        "brancas": white_agent_name,
        "pretas": black_agent_name,
        "vencedor": winner,
        "resultado": result,
        "quantidade_jogadas": plies,
        "motivo_encerramento": reason
    }


# ============================================================
# EXECUÇÃO DO TORNEIO
# ============================================================

def run_tournament():
    """
    Executa todos os confrontos entre os agentes disponíveis.
    """

    agent_names = list(AGENTS.keys())

    if GAMES_PER_MATCHUP <= 0 or GAMES_PER_MATCHUP % 2 != 0:
        raise ValueError(
            "GAMES_PER_MATCHUP deve ser um número positivo e par "
            "para garantir a alternância das cores."
        )

    matchups = list(combinations(agent_names, 2))

    individual_results = []

    # Estatísticas gerais de cada agente.
    statistics = {
        name: {
            "partidas": 0,
            "vitorias": 0,
            "derrotas": 0,
            "empates": 0,
            "limite_atingido": 0,
            "pontos": 0
        }
        for name in agent_names
    }

    # Estatísticas de confrontos diretos.
    head_to_head = {}

    total_games = len(matchups) * GAMES_PER_MATCHUP
    game_counter = 0

    print("=" * 55)
    print("INICIANDO TORNEIO DE AGENTES")
    print("=" * 55)

    for agent_a, agent_b in matchups:

        print(f"\nConfronto: {agent_a} x {agent_b}")

        head_to_head[(agent_a, agent_b)] = {
            "agente_a": agent_a,
            "agente_b": agent_b,
            "vitorias_a": 0,
            "empates": 0,
            "vitorias_b": 0,
            "limite_atingido": 0
        }

        for game_number in range(GAMES_PER_MATCHUP):

            # Alterna as cores:
            # partidas pares: A começa com brancas.
            # partidas ímpares: B começa com brancas.

            if game_number % 2 == 0:
                white_name = agent_a
                black_name = agent_b
            else:
                white_name = agent_b
                black_name = agent_a

            result = play_game(white_name, black_name)

            game_counter += 1

            # Identificação da partida.
            result["id_partida"] = game_counter
            result["confronto"] = f"{agent_a} x {agent_b}"

            individual_results.append(result)

            # Atualização das estatísticas gerais.
            statistics[agent_a]["partidas"] += 1
            statistics[agent_b]["partidas"] += 1

            # Atualização dos resultados do confronto.
            matchup = head_to_head[(agent_a, agent_b)]

            if result["resultado"] == "empate":

                statistics[agent_a]["empates"] += 1
                statistics[agent_b]["empates"] += 1

                statistics[agent_a]["pontos"] += 1
                statistics[agent_b]["pontos"] += 1

                matchup["empates"] += 1

            elif result["resultado"] == "limite_atingido":

                statistics[agent_a]["limite_atingido"] += 1
                statistics[agent_b]["limite_atingido"] += 1

                matchup["limite_atingido"] += 1

            else:

                winner = result["vencedor"]
                loser = agent_b if winner == agent_a else agent_a

                statistics[winner]["vitorias"] += 1
                statistics[loser]["derrotas"] += 1

                statistics[winner]["pontos"] += 3

                if winner == agent_a:
                    matchup["vitorias_a"] += 1
                else:
                    matchup["vitorias_b"] += 1

            print(
                f"  Partida {game_number + 1}/{GAMES_PER_MATCHUP}: "
                f"{result['resultado']} | "
                f"Vencedor: {result['vencedor'] or 'Indefinido'}"
            )

        print(
            f"  Confronto concluído: "
            f"{matchup['vitorias_a']} vitórias de {agent_a}, "
            f"{matchup['empates']} empates, "
            f"{matchup['vitorias_b']} vitórias de {agent_b}."
        )

    # ========================================================
    # CONSOLIDAÇÃO DOS RESULTADOS
    # ========================================================

    summaries = []

    for agent_name, stats in statistics.items():

        completed_games = (
            stats["vitorias"]
            + stats["derrotas"]
            + stats["empates"]
        )

        if completed_games > 0:
            win_rate = (
                stats["vitorias"] / completed_games
            ) * 100

            draw_rate = (
                stats["empates"] / completed_games
            ) * 100

            performance = (
                stats["pontos"] / (3 * completed_games)
            ) * 100
        else:
            win_rate = 0
            draw_rate = 0
            performance = 0

        summaries.append({
            "agente": agent_name,
            "partidas": stats["partidas"],
            "partidas_concluidas": completed_games,
            "vitorias": stats["vitorias"],
            "derrotas": stats["derrotas"],
            "empates": stats["empates"],
            "limite_atingido": stats["limite_atingido"],
            "pontos": stats["pontos"],
            "taxa_vitorias_pct": win_rate,
            "taxa_empates_pct": draw_rate,
            "aproveitamento_pct": performance
        })

    # ========================================================
    # SALVAMENTO DOS CSVs
    # ========================================================

    save_csv(
        INDIVIDUAL_FILE,
        individual_results,
        [
            "id_partida",
            "confronto",
            "brancas",
            "pretas",
            "vencedor",
            "resultado",
            "quantidade_jogadas",
            "motivo_encerramento"
        ]
    )

    save_csv(
        SUMMARY_FILE,
        summaries,
        [
            "agente",
            "partidas",
            "partidas_concluidas",
            "vitorias",
            "derrotas",
            "empates",
            "limite_atingido",
            "pontos",
            "taxa_vitorias_pct",
            "taxa_empates_pct",
            "aproveitamento_pct"
        ]
    )

    save_csv(
        HEAD_TO_HEAD_FILE,
        list(head_to_head.values()),
        [
            "agente_a",
            "agente_b",
            "vitorias_a",
            "empates",
            "vitorias_b",
            "limite_atingido"
        ]
    )

    # ========================================================
    # RESULTADO FINAL NO TERMINAL
    # ========================================================

    print("\n" + "=" * 55)
    print("RESULTADO FINAL DO TORNEIO")
    print("=" * 55)

    for summary in summaries:
        print(
            f"\n{summary['agente']}:"
            f"\n  Vitórias: {summary['vitorias']}"
            f"\n  Derrotas: {summary['derrotas']}"
            f"\n  Empates: {summary['empates']}"
            f"\n  Limites atingidos: {summary['limite_atingido']}"
            f"\n  Pontos: {summary['pontos']}"
            f"\n  Aproveitamento: "
            f"{summary['aproveitamento_pct']:.2f}%"
        )

    print("\nTorneio concluído!")
    print(f"Total de partidas: {total_games}")
    print(f"Partidas executadas: {game_counter}")


# ============================================================
# UTILITÁRIO PARA SALVAR CSV
# ============================================================

def save_csv(file_path, data, fieldnames):

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(data)

    print(f"Arquivo salvo: {file_path}")


# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":

    random.seed(42)

    run_tournament()
