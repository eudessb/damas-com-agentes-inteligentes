
const API_URL = "http://localhost:8000";

const boardElement = document.getElementById("board");
const statusElement = document.getElementById("game-status");
const newGameButton = document.getElementById("new-game");
const agentSelect = document.getElementById("agent");

let gameState = null;
let legalMoves = [];
let selectedPiece = null;
let possibleMoves = [];
let loading = false;

// Comunicação com a API
async function apiRequest(endpoint, options = {}) {
    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Erro na comunicação com o servidor.");
    }

    return data;
}

// Consulta o estado e os movimentos legais
async function loadGame() {
    try {
        gameState = await apiRequest("/game/state");

        if (gameState.status === "ongoing") {
            const data = await apiRequest("/game/moves");
            legalMoves = data.moves;
        } else {
            legalMoves = [];
        }

        selectedPiece = null;
        possibleMoves = [];

        updateStatus();
        renderBoard();

    } catch (error) {
        console.error(error);
        statusElement.textContent = error.message;
    }
}

// Atualiza a mensagem da partida
function updateStatus() {
    if (gameState.status === "draw") {
        statusElement.textContent = "A partida terminou em empate!";
        return;
    }

    if (gameState.status === "finished") {
        const winner = gameState.winner === 1 ? "Brancas" : "Pretas";
        statusElement.textContent = `${winner} venceram!`;
        return;
    }

    const player = gameState.current_player === 1
        ? "Brancas"
        : "Pretas";

    statusElement.textContent = `Vez das ${player}`;
}

// Desenha o tabuleiro usando os dados do backend
function renderBoard() {
    boardElement.innerHTML = "";

    for (let row = 0; row < 8; row++) {
        for (let col = 0; col < 8; col++) {

            const square = document.createElement("div");
            square.classList.add("square");

            square.classList.add(
                (row + col) % 2 === 0 ? "light" : "dark"
            );

            // Peça selecionada
            if (
                selectedPiece &&
                selectedPiece.row === row &&
                selectedPiece.col === col
            ) {
                square.classList.add("selected");
            }

            // Destinos legais
            if (possibleMoves.some(move =>
                move.row === row && move.col === col
            )) {
                square.classList.add("possible-move");
            }

            const piece = gameState.board[row][col];

            if (piece !== 0) {
                const pieceElement = document.createElement("div");

                pieceElement.classList.add("piece");

                if (piece > 0) {
                    pieceElement.classList.add("white-piece");
                } else {
                    pieceElement.classList.add("black-piece");
                }

                // Dama
                if (Math.abs(piece) === 2) {
                    pieceElement.classList.add("king");
                    pieceElement.textContent = "♛";
                }

                square.appendChild(pieceElement);
            }

            square.addEventListener("click", () => {
                handleSquareClick(row, col);
            });

            boardElement.appendChild(square);
        }
    }
}

// Retorna os movimentos legais de uma peça selecionada
function getPossibleMoves(row, col) {
    return legalMoves
        .filter(move => {
            const firstStep = move.steps[0];

            return (
                firstStep.from[0] === row &&
                firstStep.from[1] === col
            );
        })
        .map(move => {
            const lastStep = move.steps[move.steps.length - 1];

            return {
                row: lastStep.to[0],
                col: lastStep.to[1],
                moveIndex: move.id
            };
        });
}

// Trata os cliques no tabuleiro
function handleSquareClick(row, col) {
    if (loading || !gameState || gameState.status !== "ongoing") {
        return;
    }

    const piece = gameState.board[row][col];

    // Verifica se clicou em um destino possível
    const destination = possibleMoves.find(move =>
        move.row === row && move.col === col
    );

    if (selectedPiece && destination) {
        playMove(destination.moveIndex);
        return;
    }

    // Seleciona uma peça pertencente ao jogador da vez
    if (
        piece !== 0 &&
        piece * gameState.current_player > 0
    ) {
        selectedPiece = { row, col };
        possibleMoves = getPossibleMoves(row, col);
    } else {
        selectedPiece = null;
        possibleMoves = [];
    }

    renderBoard();
}

// Envia a jogada para o backend
async function playMove(moveIndex) {
    try {
        loading = true;
        statusElement.textContent = "Computador está pensando...";

        await apiRequest("/game/move", {
            method: "POST",
            body: JSON.stringify({
                move_index: moveIndex
            })
        });

        await loadGame();

    } catch (error) {
        console.error(error);
        statusElement.textContent = error.message;

    } finally {
        loading = false;
    }
}

// Solicita uma nova partida
async function newGame() {
    try {
        loading = true;
        newGameButton.disabled = true;

        await apiRequest("/game/new", {
          method: "POST",
          body: JSON.stringify({
            agent_name: agentSelect.value
          })
        });

        await loadGame();

    } catch (error) {
        console.error(error);
        statusElement.textContent = error.message;

    } finally {
        loading = false;
        newGameButton.disabled = false;
    }
}

newGameButton.addEventListener("click", newGame);

// Carrega a partida ao abrir a página
loadGame();
