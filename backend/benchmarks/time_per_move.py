
import csv
import copy
import random
import statistics
import time
import tracemalloc

from pathlib import Path

from src.game.game import CheckersGame
from src.game.board import Board

from src.agents.random_agent import RandomAgent
from src.agents.greedy_agent import GreedyAgent
#from src.agents.minimax_agent import MinimaxAgent
from src.agents.mcts_agent import MCTSAgent


# Todos os agentes participantes do benchmark
AGENTS = {
    "Random": RandomAgent,
    "Greedy": GreedyAgent,
    #"Minimax": MinimaxAgent,
    "MCTS": MCTSAgent,
}


RESULTS_DIR = Path(__file__).parent / "results"

RAW_FILE = RESULTS_DIR / "tempo_por_jogada.csv"
SUMMARY_FILE = RESULTS_DIR / "tempo_por_jogada_resumo.csv"


def generate_positions(
    number_of_positions=30,
    max_plies=200,
    max_games=100
):
    """
    Gera posições de tabuleiro por meio de partidas
    aleatórias entre dois RandomAgents.
    """

    positions = []
    random_agent = RandomAgent()

    for _ in range(max_games):

        if len(positions) >= number_of_positions:
            break

        game = CheckersGame()
        plies = 0

        while not game.is_over() and plies < max_plies:

            if game.current_player == Board.BLACK:
                positions.append(copy.deepcopy(game))

                if len(positions) >= number_of_positions:
                    break

            move = random_agent.choose_move(game)

            if move is None:
                break

            game.play_move(move)
            plies += 1

    if len(positions) < number_of_positions:
        raise RuntimeError(
            f"Foram geradas apenas {len(positions)} posições."
        )

    return positions


def measure_agent(agent_name, agent_class, positions, repetitions=3):
    """
    Mede o tempo e o pico adicional de memória
    de cada agente ao escolher uma jogada.
    """

    records = []
    times = []
    memories = []

    for position_index, original_game in enumerate(positions, start=1):

        for repetition in range(1, repetitions + 1):

            # Cada execução recebe uma cópia da mesma posição.
            game = copy.deepcopy(original_game)

            legal_moves = game.get_legal_moves()
            agent = agent_class()

            # Memória atual antes da decisão.
            memory_before, _ = tracemalloc.get_traced_memory()

            # Reinicia o pico para esta medição.
            tracemalloc.reset_peak()

            # Mede somente o tempo de decisão.
            start = time.perf_counter()

            move = agent.choose_move(game)

            elapsed = time.perf_counter() - start

            elapsed_ms = elapsed * 1000

            # Obtém o pico de memória durante a decisão.
            _, memory_peak = tracemalloc.get_traced_memory()

            # Calcula o pico adicional em MB.
            memory_peak_mb = max(
                0,
                memory_peak - memory_before
            ) / (1024 ** 2)

            if move not in legal_moves:
                raise ValueError(
                    f"{agent_name} retornou um movimento inválido "
                    f"na posição {position_index}."
                )

            times.append(elapsed_ms)
            memories.append(memory_peak_mb)

            records.append({
                "agente": agent_name,
                "posicao": position_index,
                "repeticao": repetition,
                "tempo_ms": elapsed_ms,
                "memoria_pico_mb": memory_peak_mb
            })

    # Estatísticas de tempo
    time_summary = {
        "media_ms": statistics.mean(times),
        "mediana_ms": statistics.median(times),
        "maximo_ms": max(times),
        "desvio_padrao_ms": (
            statistics.stdev(times) if len(times) > 1 else 0
        )
    }

    # Estatísticas de memória
    memory_summary = {
        "memoria_media_mb": statistics.mean(memories),
        "memoria_maxima_mb": max(memories),
        "memoria_desvio_padrao_mb": (
            statistics.stdev(memories) if len(memories) > 1 else 0
        )
    }

    summary = {
        "agente": agent_name,
        "quantidade_medicoes": len(times),
        **time_summary,
        **memory_summary
    }

    return records, summary


def save_results(raw_records, summaries):
    """
    Salva as medições individuais e as estatísticas
    consolidadas em arquivos CSV.
    """

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Resultados individuais
    with open(RAW_FILE, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "agente",
                "posicao",
                "repeticao",
                "tempo_ms",
                "memoria_pico_mb"
            ]
        )

        writer.writeheader()
        writer.writerows(raw_records)

    # Resumo estatístico
    with open(SUMMARY_FILE, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "agente",
                "quantidade_medicoes",
                "media_ms",
                "mediana_ms",
                "maximo_ms",
                "desvio_padrao_ms",
                "memoria_media_mb",
                "memoria_maxima_mb",
                "memoria_desvio_padrao_mb"
            ]
        )

        writer.writeheader()
        writer.writerows(summaries)


def run_benchmark():

    number_of_positions = 30
    repetitions = 3

    print("Gerando posições de teste...")

    positions = generate_positions(number_of_positions)

    all_records = []
    all_summaries = []

    # Inicia o monitoramento uma única vez.
    tracemalloc.start()

    try:

        for agent_name, agent_class in AGENTS.items():

            print(f"Medindo {agent_name}...")

            records, summary = measure_agent(
                agent_name,
                agent_class,
                positions,
                repetitions
            )

            all_records.extend(records)
            all_summaries.append(summary)

    finally:
        # Encerra o monitoramento mesmo se ocorrer um erro.
        tracemalloc.stop()

    save_results(all_records, all_summaries)

    print("\nBenchmark concluído!")

    print(f"Resultados individuais: {RAW_FILE}")
    print(f"Resumo estatístico: {SUMMARY_FILE}")

    print("\nResumo dos agentes:")

    for summary in all_summaries:
        print(f"\n{summary['agente']}")
        print(f"Tempo médio: {summary['media_ms']:.4f} ms")
        print(
            f"Memória média: "
            f"{summary['memoria_media_mb']:.6f} MB"
        )
        print(
            f"Memória máxima: "
            f"{summary['memoria_maxima_mb']:.6f} MB"
        )


if __name__ == "__main__":
    random.seed(42)
    run_benchmark()
