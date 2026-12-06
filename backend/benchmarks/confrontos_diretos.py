# Gera o heatmap de confrontos diretos entre os agentes.
#
# Uso (a partir da pasta backend/):
#     python -m benchmarks.confrontos_diretos
#     python -m benchmarks.confrontos_diretos --csv benchmarks/results/confrontos_diretos.csv
#     python -m benchmarks.confrontos_diretos --csv dados.csv --saida grafico.png --mostrar
#
# Formato esperado do CSV (uma linha por par de agentes):
#     agente_a,agente_b,vitorias_a,empates,vitorias_b,limite_atingido
#
# Leitura do heatmap:
#     - Cada célula mostra a taxa de vitória do agente da LINHA contra o agente da COLUNA.
#     - Dentro da célula: a taxa (%) e o placar V-E-D (vitórias, empates, derrotas) da linha.
#     - Verde = a linha domina a coluna; vermelho = a coluna domina a linha.
#     - Células cinza = sem partidas (diagonal ou par não disputado).
# Os agentes são ordenados do mais forte para o mais fraco (pontos totais:
# vitória = 1, empate = 0,5).
#
# Se um mesmo par aparecer em mais de uma linha, os resultados são somados.

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

CSV_PADRAO = Path("benchmarks/results/confrontos_diretos.csv")
SAIDA_PADRAO = Path("benchmarks/results/confrontos_diretos.png")


def ler_csv(caminho):
    """
    Lê o CSV e devolve:
      - placares[(x, y)] = (vitorias_de_x, empates, vitorias_de_y) para cada par ordenado
      - limites: total de partidas encerradas pelo limite de jogadas
      - agentes: nomes na ordem de aparição
    """
    placares = defaultdict(lambda: [0, 0, 0])
    limites = 0
    agentes = []

    with open(caminho, newline="", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            a, b = linha["agente_a"], linha["agente_b"]
            va, emp, vb = int(linha["vitorias_a"]), int(linha["empates"]), int(linha["vitorias_b"])
            limites += int(linha.get("limite_atingido") or 0)

            for nome in (a, b):
                if nome not in agentes:
                    agentes.append(nome)

            # Visão do agente A contra B e a visão espelhada de B contra A.
            placares[(a, b)][0] += va
            placares[(a, b)][1] += emp
            placares[(a, b)][2] += vb
            placares[(b, a)][0] += vb
            placares[(b, a)][1] += emp
            placares[(b, a)][2] += va

    if not agentes:
        raise ValueError(f"O arquivo {caminho} não tem dados.")
    return placares, limites, agentes


def ordenar_agentes(agentes, placares):
    """Ordena do mais forte para o mais fraco (vitória = 1 ponto, empate = 0,5)."""

    def pontos(nome):
        total = 0.0
        for (x, _), (v, e, _d) in placares.items():
            if x == nome:
                total += v + 0.5 * e
        return total

    return sorted(agentes, key=pontos, reverse=True)


def montar_matriz(agentes, placares):
    """Matriz de taxa de vitória (%) da linha contra a coluna; NaN onde não há partidas."""
    n = len(agentes)
    matriz = np.full((n, n), np.nan)
    for i, linha in enumerate(agentes):
        for j, coluna in enumerate(agentes):
            if i == j:
                continue
            v, e, d = placares.get((linha, coluna), (0, 0, 0))
            total = v + e + d
            if total > 0:
                matriz[i, j] = 100 * v / total
    return matriz


def gerar_grafico(agentes, placares, limites, saida, mostrar=False):
    agentes = ordenar_agentes(agentes, placares)
    matriz = montar_matriz(agentes, placares)
    n = len(agentes)

    cmap = plt.get_cmap("RdYlGn").copy()
    cmap.set_bad("#e0e0e0")  # diagonal e pares sem partidas

    tamanho = max(5.5, 1.9 * n + 2.2)
    fig, ax = plt.subplots(figsize=(tamanho, tamanho * 0.88))

    img = ax.imshow(np.ma.masked_invalid(matriz), cmap=cmap, vmin=0, vmax=100)

    for i, linha in enumerate(agentes):
        for j, coluna in enumerate(agentes):
            if i == j:
                ax.text(j, i, "—", ha="center", va="center", color="#777777", fontsize=14)
                continue
            v, e, d = placares.get((linha, coluna), (0, 0, 0))
            if v + e + d == 0:
                ax.text(j, i, "sem\npartidas", ha="center", va="center",
                        color="#777777", fontsize=9)
                continue
            valor = matriz[i, j]
            cor = "white" if valor < 15 or valor > 85 else "black"
            ax.text(j, i - 0.08, f"{valor:.0f}%", ha="center", va="center",
                    color=cor, fontsize=15, fontweight="bold")
            ax.text(j, i + 0.22, f"{v}V · {e}E · {d}D", ha="center", va="center",
                    color=cor, fontsize=9)

    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(agentes, fontsize=11)
    ax.set_yticklabels(agentes, fontsize=11)
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    ax.set_xlabel("Adversário (coluna)", fontsize=10, labelpad=10)
    ax.set_ylabel("Agente (linha)", fontsize=10)

    # Grade branca entre as células.
    ax.set_xticks(np.arange(-0.5, n, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2.5)
    ax.tick_params(which="both", length=0)

    cbar = fig.colorbar(img, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Taxa de vitória da linha contra a coluna (%)")

    fig.suptitle("Confrontos diretos entre os agentes", fontsize=14, y=0.98)

    rodape = "V = vitórias · E = empates · D = derrotas (do ponto de vista da linha)"
    if limites > 0:
        rodape += f"\nPartidas encerradas pelo limite de jogadas: {limites}"
    fig.text(0.5, 0.01, rodape, ha="center", fontsize=9, style="italic")

    fig.tight_layout(rect=(0, 0.06, 1, 0.95))

    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(saida, dpi=150)
    print(f"Gráfico salvo em: {saida}")

    if mostrar:
        plt.show()
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(
        description="Gera o heatmap de confrontos diretos entre os agentes."
    )
    parser.add_argument("--csv", type=Path, default=CSV_PADRAO, help="CSV de entrada")
    parser.add_argument("--saida", type=Path, default=SAIDA_PADRAO, help="PNG de saída")
    parser.add_argument("--mostrar", action="store_true", help="abre a janela do gráfico")
    args = parser.parse_args()

    placares, limites, agentes = ler_csv(args.csv)
    gerar_grafico(agentes, placares, limites, args.saida, args.mostrar)


if __name__ == "__main__":
    main()
