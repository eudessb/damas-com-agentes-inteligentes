import random
import time

from src.game.game import CheckersGame, apply_move
from src.game.rules import get_legal_moves

from .base_agent import BaseAgent
from .heuristics import evaluate_board


class MinimaxAgent(BaseAgent):
    def __init__(self, name="Minimax", depth=4):
        super().__init__(name)
        self.max_depth = depth
        self.last_move_time_ms = 0.0
        self.nodes_evaluated = 0

    def choose_move(self, game: CheckersGame):
        start = time.perf_counter()
        self.nodes_evaluated = 0
        legal_moves = game.get_legal_moves()
        root_player = game.current_player

        if not legal_moves:
            return None

        if len(legal_moves) == 1:
            self.last_move_time_ms = (time.perf_counter() - start) * 1000
            return legal_moves[0]
        best_score = float("-inf")
        best_moves = []
        alpha = float("-inf")
        beta = float("inf")

        for move in legal_moves:
            sim_board = game.board.clone()
            apply_move(sim_board, move=move)
            score = self._minimax(
                sim_board, self.max_depth - 1, alpha, beta, False, root_player
            )
            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)
            alpha = max(alpha, best_score)
        self.last_move_time_ms = (time.perf_counter() - start) * 1000
        return random.choice(best_moves)

    def _minimax(self, board, depth, alpha, beta, maximizing_player, root_player):
        """Função recursiva para minimax. Desce na árvore até atingir um estado terminal."""
        self.nodes_evaluated += 1
        current_player = root_player if maximizing_player else -root_player
        legal_moves = get_legal_moves(board, current_player)

        if not legal_moves:
            return -10000.0 - depth if maximizing_player else 10000 + depth
        if depth == 0:
            return evaluate_board(board, root_player)

        if maximizing_player:  # Lógica para max
            max_eval = float("-inf")

            for move in legal_moves:
                sim_board = board.clone()
                apply_move(sim_board, move=move)
                eval_score = self._minimax(
                    board=sim_board,
                    root_player=root_player,
                    depth=depth - 1,
                    maximizing_player=False,
                    alpha=alpha,
                    beta=beta,
                )
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)

                if beta <= alpha:  # poda beta
                    break

            return max_eval
        else:  # Lógica para min
            min_eval = float("inf")

            for move in legal_moves:
                sim_board = board.clone()
                apply_move(sim_board, move=move)
                eval_score = self._minimax(
                    board=sim_board,
                    root_player=root_player,
                    depth=depth - 1,
                    maximizing_player=True,
                    alpha=alpha,
                    beta=beta,
                )
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)  # poda alfa

                if beta <= alpha:
                    break

            return min_eval
