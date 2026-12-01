
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.game.game import CheckersGame
from src.game.board import Board
from src.agents.random_agent import RandomAgent
#from src.agents.greedy_agent import GreedyAgent
#from src.agents.minimax_agent import MinimaxAgent
#from src.agents.mcts_agent import MCTSAgent

app = FastAPI(
    title="Damas com Agentes Inteligentes",
    description="API para o jogo de damas brasileiras",
    version="1.0.0"
)

# Permite que o frontend acesse o backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Partida atual
game = CheckersGame()
agent = RandomAgent()
selected_agent = "random"

def create_agent(agent_name):
    agents = {
        "random": RandomAgent,
        #"greedy": GreedyAgent,
        #"minimax": MinimaxAgent,
        #"mcts": MCTSAgent,
    }

    if agent_name not in agents:
        raise ValueError(f"Agente '{agent_name}' não disponível.")

    return agents[agent_name]()


class MoveRequest(BaseModel):
    move_index: int

class NewGameRequest(BaseModel):
    agent_name:str

def serialize_move(move):
    """Converte um movimento ou sequência para JSON."""
    steps = move if isinstance(move, list) else [move]

    return [
        {
            "from": list(step["from"]),
            "to": list(step["to"]),
            "capture": (
                list(step["capture"])
                if "capture" in step else None
            )
        }
        for step in steps
    ]


def get_game_state():
    result = game.get_result()

    return {
        "board": game.board.grid,
        "current_player": game.current_player,
        "status": game.status,
        "winner": result["winner"],
        "draw_reason": game.draw_reason,
        "selected_agent": selected_agent
    }


@app.get("/")
def home():
    return {
        "message": "API de Damas com Agentes Inteligentes funcionando!"
    }


@app.post("/game/new")
def new_game(request: NewGameRequest):
    global game, agent, selected_agent

    try:
        agent = create_agent(request.agent_name)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    selected_agent = request.agent_name
    game = CheckersGame()

    return get_game_state()


@app.get("/game/state")
def get_state():
    return get_game_state()


@app.get("/game/moves")
def get_moves():
    moves = game.get_legal_moves()

    return {
        "moves": [
            {
                "id": index,
                "steps": serialize_move(move)
            }
            for index, move in enumerate(moves)
        ]
    }


@app.post("/game/move")
def play_move(request: MoveRequest):
    legal_moves = game.get_legal_moves()

    if request.move_index < 0 or request.move_index >= len(legal_moves):
        raise HTTPException(
            status_code=400,
            detail="Índice de movimento inválido."
        )

    try:
        game.play_move(legal_moves[request.move_index])

        play_agent_turn()
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return get_game_state()


def play_agent_turn():
    if game.status != "ongoing":
        return None

    # O agente joga com as peças pretas
    if game.current_player != Board.BLACK:
        return None

    move = agent.choose_move(game)

    if move is None:
        return None

    game.play_move(move)

    return move
