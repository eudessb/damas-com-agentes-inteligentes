import math

from src.game.rules import get_legal_moves


class MCTSNode:
    """Nó para representar um estado específico do jogo. Feito especificamente para o agente do MCTS"""

    def __init__(self, board, player, parent=None, move=None) -> None:
        self.board = board
        self.player = player
        self.parent = parent
        self.move = move
        self.children = []
        self.untried_moves = get_legal_moves(board, player)
        self.visits = 0
        self.wins = 0

    def is_fully_expanded(self):
        """Retorna `True` se a árvore estiver totalmente expandida"""
        return len(self.untried_moves) == 0

    def best_child(self, c_param=1.414):
        """Utilizado pelo agente para descer na árvore,sempre selecionando o melhor filho
        até alcançar um nó com jogadas não exploradas ou um estado final do jogo."""
        best_score = float("-inf")
        best_filho = None
        for child in self.children:
            # Lógica para o UCB1
            p1 = child.wins / child.visits
            p2 = math.sqrt(math.log(self.visits) / child.visits)
            score = p1 + c_param * (p2)

            if score > best_score:
                best_filho = child
                best_score = score
        return best_filho
