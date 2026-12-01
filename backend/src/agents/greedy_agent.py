import random
import time

from base_agent import BaseAgent
from game.game import CheckersGame, apply_move

from backend.src.agents.heuristics import evaluate_board


class GreedyAgent(BaseAgent):
    def __init__(self, name="Greedy", weights=None):
        super().__init__(name)
        self.weights = weights
        self.last_move_time_ms = 0.0
        self.nodes_evaluated = 0.0

    def choose_move(self, game: CheckersGame):
        start = time.perf_counter()
        self.nodes_evaluated = 0

        legal_moves = game.get_legal_moves()

        if not legal_moves:
            return None
        player = game.current_player

        if len(legal_moves) == 1:
            self.last_move_time_ms = (time.perf_counter() - start) * 1000
            return legal_moves[0]

        best_score = float("-inf")
        best_moves = []

        for move in legal_moves:
            sim_board = game.board.clone()

            apply_move(sim_board, move)

            board_state = tuple(
                item
                for sublista in sim_board.grid
                for item in sublista  # Para acessar a posição da próxima chave
            )

            score = evaluate_board(sim_board, player)
            next_key = (board_state, -player)

            count = game.position_counts.get(next_key, 0)

            # Caso a mesma posição se repita 3 vezes no tabuleiro, acabando em empate.
            if count >= 2:
                if score > 0:
                    score -= 2.0  # Penaliza se o agente estiver vencendo e permitir o empate.
                elif score < 0:
                    score += 2.0  # Premia caso transforme uma situação desfavorável em empate.

            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)

            self.nodes_evaluated += 1

        self.last_move_time_ms = (time.perf_counter() - start) * 1000
        return random.choice(best_moves)
