from abc import ABC, abstractmethod


class BaseAgent(ABC):
    def __init__(self, name):
        self.name = name
        self.last_move_time_ms = 0.0 
        self.nodes_evaluated = 0.0

    @abstractmethod
    def choose_move(self, game):
        """
        Recebe uma partida e retorna um movimento legal.
        """

    def __str__(self):
        return self.name
