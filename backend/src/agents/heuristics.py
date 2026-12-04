from src.game.board import Board


def evaluate_board(tabuleiro: Board, player, weights=None):
    """Função heurística para avaliar o estado atual do tabuleiro peça por peça e retornar o score"""

    score = 0.0
    for row in range(tabuleiro.SIZE):
        for col in range(tabuleiro.SIZE):
            if (row + col) % 2 == 1:
                piece = tabuleiro.get_piece(row=row, col=col)

                if piece == tabuleiro.EMPTY:
                    continue

                if piece == tabuleiro.WHITE:
                    score += 3.0
                    score += (7 - row) * 0.1
                elif piece == tabuleiro.WHITE_KING:
                    score += 5.5

                elif piece == tabuleiro.BLACK:
                    score += -3.0
                    score -= row * 0.1
                elif piece == tabuleiro.BLACK_KING:
                    score += -5.5

                if col == 0 or col == 7:
                    score += 0.2 if piece > 0 else -0.2
                if row in [3, 4] and col in [2, 3, 4, 5]:
                    score += 0.15 if piece == tabuleiro.WHITE else -0.15

    return score if player == Board.WHITE else -score
