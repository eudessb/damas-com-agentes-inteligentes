
import csv
from pathlib import Path

import matplotlib.pyplot as plt


# Caminhos
RESULTS_DIR = Path(__file__).parent / "results"

INPUT_FILE = RESULTS_DIR / "tempo_por_jogada_resumo.csv"

OUTPUT_DIR = RESULTS_DIR / "graficos_memoria"


def load_data():
    """
    Lê os resultados consolidados do benchmark.
    """

    data = []

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            data.append({
                "agente": row["agente"],
                "memoria_media_mb": float(row["memoria_media_mb"]),
                "memoria_maxima_mb": float(row["memoria_maxima_mb"]),
                "memoria_desvio_padrao_mb": float(
                    row["memoria_desvio_padrao_mb"]
                )
            })

    if not data:
        raise ValueError("O arquivo CSV não possui resultados.")

    return data


def plot_metric(data, column, title, ylabel, filename):
    """
    Gera gráfico de barras com escala logarítmica
    para comparar o consumo de memória dos agentes.
    """

    agents = [row["agente"] for row in data]
    values = [row[column] for row in data]

    plt.figure(figsize=(10, 6))

    bars = plt.bar(
        agents,
        values,
        width=0.55
    )

    # Escala logarítmica no eixo Y
    plt.yscale("log")

    plt.title(title, fontsize=14, pad=15)
    plt.xlabel("Agente", fontsize=11)
    plt.ylabel(f"{ylabel} (escala logarítmica)", fontsize=11)

    plt.grid(
        axis="y",
        linestyle="--",
        alpha=0.4,
        which="both"
    )

    # Valores sobre as barras
    for bar, value in zip(bars, values):

        plt.annotate(
            f"{value:.6f} MB",
            xy=(bar.get_x() + bar.get_width() / 2, value),
            xytext=(0, 7),
            textcoords="offset points",
            ha="center",
            fontsize=9
        )

    plt.tight_layout()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / filename

    plt.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"Gráfico salvo: {output_file}")

    plt.close()


def run():

    print("Lendo resultados de memória...")

    data = load_data()

    # 1. Memória média
    plot_metric(
        data,
        column="memoria_media_mb",
        title="Consumo médio de memória por agente",
        ylabel="Memória média (MB)",
        filename="memoria_media.png"
    )

    # 2. Memória máxima
    plot_metric(
        data,
        column="memoria_maxima_mb",
        title="Consumo máximo de memória por agente",
        ylabel="Memória máxima (MB)",
        filename="memoria_maxima.png"
    )

    # 3. Desvio padrão da memória
    plot_metric(
        data,
        column="memoria_desvio_padrao_mb",
        title="Desvio padrão do consumo de memória",
        ylabel="Desvio padrão (MB)",
        filename="memoria_desvio_padrao.png"
    )

    print("\nTodos os gráficos foram gerados!")


if __name__ == "__main__":
    run()
