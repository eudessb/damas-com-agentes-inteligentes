import random
import time

from src.game.game import CheckersGame, apply_move

from src.game.rules import get_legal_moves

from .base_agent import BaseAgent
from .mcts_node import MCTSNode


class MCTSAgent(BaseAgent):
    def __init__(
        self, name="MCTS", iterations=500, c_param=1.414, max_rollout_steps=80
    ):
        super().__init__(name)
        self.iterations = iterations
        self.max_rollout_steps = max_rollout_steps
        self.c_param = c_param
        self.last_move_time_ms = 0.0
        self.nodes_evaluated = 0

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

        root = MCTSNode(board=game.board.clone(), player=player)

        for _ in range(self.iterations):
            node: MCTSNode = root

            while node.is_fully_expanded() and len(node.children) != 0:
                node = node.best_child(self.c_param)

            if len(node.untried_moves) > 0:
                move = node.untried_moves.pop(random.randrange(len(node.untried_moves)))

                next_board = node.board.clone()
                apply_move(next_board, move)

                child = MCTSNode(
                    board=next_board, player=-node.player, parent=node, move=move
                )

                node.children.append(child)
                node = child
            winner = self._simulate_rollout(node.board, node.player)
            self._backpropagate(node, winner)

        best_node = max(root.children, key=lambda c: c.visits)
        self.nodes_evaluated = root.visits
        self.last_move_time_ms = (time.perf_counter() - start) * 1000
        return best_node.move

    def _simulate_rollout(self, node_board: MCTSNode, current):
        """Executa um rollout aleatório a partir de um estado até o fim do jogo"""
        sim_board = node_board.clone()

        for _ in range(self.max_rollout_steps):
            moves = get_legal_moves(sim_board, current)

            if not moves:
                return -current
            else:
                move = random.choice(moves)
                apply_move(sim_board, move)
                current = -current

        return None

    def _backpropagate(self, node, winner):
        """Propraga de volta até a raiz, a partir do nó simulado, o resultado da simulação. Atualiza visitas e vitórias"""
        while node is not None:
            node.visits += 1
            if winner is None:
                node.wins += 0.5
            if winner == -node.player:
                node.wins += 1.0

            node = node.parent
