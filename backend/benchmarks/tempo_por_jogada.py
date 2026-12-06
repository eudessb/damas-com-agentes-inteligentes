import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

CSV_PADRAO = Path("benchmarks/results/tempo_por_jogada_resumo.csv")
SAIDA_PADRAO = Path("benchmarks/results/tempo_por_jogada.png")


def ler_csv(caminho):
    """Lê o CSV e devolve uma lista de dicionários com os valores numéricos."""
    with open(caminho, newline="", encoding="utf-8") as f:
        linhas = []
        for linha in csv.DictReader(f):
            linhas.append(
                {
                    "agente": linha["agente"],
                    "n": int(linha["quantidade_medicoes"]),
                    "media": float(linha["media_ms"]),
                    "mediana": float(linha["mediana_ms"]),
                    "maximo": float(linha["maximo_ms"]),
                    "desvio": float(linha["desvio_padrao_ms"]),
                }
            )
    if not linhas:
        raise ValueError(f"O arquivo {caminho} não tem dados.")
    return linhas


def formatar_ms(valor):
    """Formata o valor com precisão adequada para a ordem de grandeza."""
    if valor >= 100:
        return f"{valor:.0f} ms"
    if valor >= 1:
        return f"{valor:.1f} ms"
    return f"{valor:.3f} ms"


def gerar_grafico(dados, saida, mostrar=False):
    agentes = [d["agente"] for d in dados]
    medias = [d["media"] for d in dados]
    medianas = [d["mediana"] for d in dados]
    maximos = [d["maximo"] for d in dados]
    desvios = [d["desvio"] for d in dados]

    # Em escala log o limite inferior da barra de erro não pode ser <= 0.
    # Se média - desvio ficar abaixo de zero, limitamos o erro inferior.
    erro_inferior = [min(d, m * 0.95) for m, d in zip(medias, desvios)]
    erro_superior = desvios

    cores = plt.cm.tab10.colors
    posicoes = range(len(agentes))

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.bar(
        posicoes,
        medias,
        color=[cores[i % len(cores)] for i in posicoes],
        alpha=0.75,
        edgecolor="black",
        linewidth=0.8,
        yerr=[erro_inferior, erro_superior],
        capsize=6,
        error_kw={"elinewidth": 1.4, "ecolor": "black"},
        label="Média ± desvio padrão",
        zorder=2,
    )
    ax.scatter(
        posicoes,
        medianas,
        marker="D",
        s=55,
        color="white",
        edgecolor="black",
        linewidth=1.2,
        label="Mediana",
        zorder=4,
    )
    ax.scatter(
        posicoes,
        maximos,
        marker="v",
        s=65,
        color="crimson",
        edgecolor="black",
        linewidth=0.8,
        label="Máximo",
        zorder=4,
    )

    # Rótulo com a média acima de cada barra (acima do máximo, para não colidir).
    for i, d in enumerate(dados):
        ax.annotate(
            f"média {formatar_ms(d['media'])}\n(n={d['n']})",
            xy=(i, d["maximo"]),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax.set_yscale("log")
    ax.set_xticks(list(posicoes))
    ax.set_xticklabels(agentes, fontsize=11)
    ax.set_ylabel("Tempo por jogada (ms) — escala logarítmica")
    ax.set_title("Tempo de decisão por jogada de cada agente")
    ax.grid(axis="y", which="both", linestyle="--", alpha=0.4, zorder=0)

    # Folga nos limites para caber barras de erro e rótulos.
    menor = min(min(medianas), min(m - e for m, e in zip(medias, erro_inferior)))
    ax.set_ylim(menor / 2.5, max(maximos) * 6)
    ax.legend(loc="upper left")

    fig.tight_layout()

    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(saida, dpi=150)
    print(f"Gráfico salvo em: {saida}")

    if mostrar:
        plt.show()
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Gera o gráfico de tempo por jogada de cada agente (escala logarítmica).")
    parser.add_argument("--csv", type=Path, default=CSV_PADRAO, help="CSV de entrada")
    parser.add_argument("--saida", type=Path, default=SAIDA_PADRAO, help="PNG de saída")
    parser.add_argument("--mostrar", action="store_true", help="abre a janela do gráfico")
    args = parser.parse_args()

    dados = ler_csv(args.csv)
    gerar_grafico(dados, args.saida, args.mostrar)


if __name__ == "__main__":
    main()
