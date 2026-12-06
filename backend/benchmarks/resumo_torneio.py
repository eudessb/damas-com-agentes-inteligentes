
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

CSV_PADRAO = Path("benchmarks/results/resumo_agentes.csv")
SAIDA_PADRAO = Path("benchmarks/results/torneio_resumo.png")

COR_VITORIA = "#2e8b57"
COR_EMPATE = "#9e9e9e"
COR_DERROTA = "#c0392b"


def ler_csv(caminho):
    """Lê o CSV e devolve os agentes ordenados por aproveitamento (maior primeiro)."""
    with open(caminho, newline="", encoding="utf-8") as f:
        linhas = []
        for linha in csv.DictReader(f):
            linhas.append(
                {
                    "agente": linha["agente"],
                    "partidas": int(linha["partidas"]),
                    "concluidas": int(linha["partidas_concluidas"]),
                    "vitorias": int(linha["vitorias"]),
                    "derrotas": int(linha["derrotas"]),
                    "empates": int(linha["empates"]),
                    "limite": int(linha["limite_atingido"]),
                    "pontos": float(linha["pontos"]),
                    "aproveitamento": float(linha["aproveitamento_pct"]),
                }
            )
    if not linhas:
        raise ValueError(f"O arquivo {caminho} não tem dados.")
    linhas.sort(key=lambda d: (d["aproveitamento"], d["pontos"]), reverse=True)
    return linhas


def desenhar_resultados(ax, dados):
    """Barras horizontais empilhadas com % de vitórias, empates e derrotas."""
    posicoes = list(range(len(dados)))
    esquerda = [0.0] * len(dados)

    categorias = [
        ("vitorias", "Vitórias", COR_VITORIA),
        ("empates", "Empates", COR_EMPATE),
        ("derrotas", "Derrotas", COR_DERROTA),
    ]

    for chave, rotulo, cor in categorias:
        larguras = []
        for d in dados:
            total = d["vitorias"] + d["empates"] + d["derrotas"]
            larguras.append(100 * d[chave] / total if total else 0.0)

        ax.barh(
            posicoes,
            larguras,
            left=esquerda,
            color=cor,
            edgecolor="white",
            linewidth=1.0,
            label=rotulo,
            zorder=2,
        )

        # Mostra a contagem dentro do segmento (só se couber).
        for i, (larg, ini, d) in enumerate(zip(larguras, esquerda, dados)):
            if larg >= 6:
                ax.text(
                    ini + larg / 2,
                    i,
                    f"{d[chave]}",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=11,
                    fontweight="bold",
                )
        esquerda = [e + larg for e, larg in zip(esquerda, larguras)]

    ax.set_yticks(posicoes)
    ax.set_yticklabels([d["agente"] for d in dados], fontsize=11)
    ax.invert_yaxis()  # melhor agente no topo
    ax.set_xlim(0, 100)
    ax.set_xlabel("% das partidas concluídas (número dentro da barra = partidas)")
    ax.set_title("Resultados por agente")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.08), ncol=3, frameon=False)
    ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)


def desenhar_aproveitamento(ax, dados):
    """Barras horizontais com o aproveitamento (%) e os pontos de cada agente."""
    posicoes = list(range(len(dados)))
    valores = [d["aproveitamento"] for d in dados]
    cores = plt.cm.tab10.colors

    ax.barh(
        posicoes,
        valores,
        color=[cores[i % len(cores)] for i in posicoes],
        alpha=0.85,
        edgecolor="black",
        linewidth=0.8,
        zorder=2,
    )

    for i, d in enumerate(dados):
        pontos = f"{d['pontos']:.0f}" if d["pontos"] == int(d["pontos"]) else f"{d['pontos']:.1f}"
        ax.text(
            d["aproveitamento"] + 1.5,
            i,
            f"{d['aproveitamento']:.1f}%  ({pontos} pts)",
            va="center",
            fontsize=10,
        )

    ax.set_yticks(posicoes)
    ax.set_yticklabels([d["agente"] for d in dados], fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, 125)  # folga à direita para os rótulos
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("Aproveitamento (%)")
    ax.set_title("Aproveitamento (ranking)")
    ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)


def gerar_grafico(dados, saida, mostrar=False):
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13, 0.9 * len(dados) + 3.8), gridspec_kw={"width_ratios": [1.15, 1]}
    )

    desenhar_resultados(ax1, dados)
    desenhar_aproveitamento(ax2, dados)

    partidas = max(d["partidas"] for d in dados)
    fig.suptitle(f"Resumo do torneio ({partidas} partidas por agente)", fontsize=14, y=0.99)

    # Avisa se alguma partida terminou pelo limite de jogadas (não por vitória/derrota/empate).
    com_limite = [d for d in dados if d["limite"] > 0]
    if com_limite:
        aviso = "; ".join(f"{d['agente']}: {d['limite']}" for d in com_limite)
        fig.text(
            0.5,
            0.005,
            f"Partidas encerradas pelo limite de jogadas — {aviso}",
            ha="center",
            fontsize=9,
            style="italic",
        )

    fig.tight_layout(rect=(0, 0.03, 1, 0.96))

    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(saida, dpi=150)
    print(f"Gráfico salvo em: {saida}")

    if mostrar:
        plt.show()
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(
        description="Gera o resumo gráfico do torneio entre os agentes."
    )
    parser.add_argument("--csv", type=Path, default=CSV_PADRAO, help="CSV de entrada")
    parser.add_argument("--saida", type=Path, default=SAIDA_PADRAO, help="PNG de saída")
    parser.add_argument("--mostrar", action="store_true", help="abre a janela do gráfico")
    args = parser.parse_args()

    dados = ler_csv(args.csv)
    gerar_grafico(dados, args.saida, args.mostrar)


if __name__ == "__main__":
    main()
