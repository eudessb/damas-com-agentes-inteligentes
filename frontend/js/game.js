
const boardElement = document.getElementById("board");
const statusElement = document.getElementById("game-status");

const EMPTY = 0;
const WHITE = 1;
const BLACK = -1;

let board = [];
let selectedPiece = null;
let possibleMoves = [];
let currentPlayer = WHITE;

function createInitialBoard() {
    board = Array.from({ length: 8 }, () => Array(8).fill(EMPTY));

    for (let row = 0; row < 3; row++) {
        for (let col = 0; col < 8; col++) {
            if ((row + col) % 2 === 1) {
                board[row][col] = BLACK;
            }
        }
    }

    for (let row = 5; row < 8; row++) {
        for (let col = 0; col < 8; col++) {
            if ((row + col) % 2 === 1) {
                board[row][col] = WHITE;
            }
        }
    }
}

function renderBoard() {
    boardElement.innerHTML = "";

    for (let row = 0; row < 8; row++) {
        for (let col = 0; col < 8; col++) {

            const square = document.createElement("div");
            square.classList.add("square");

            square.classList.add(
                (row + col) % 2 === 0 ? "light" : "dark"
            );

            if (selectedPiece &&
                selectedPiece.row === row &&
                selectedPiece.col === col) {
                square.classList.add("selected");
            }

            if (possibleMoves.some(move =>
                move.row === row && move.col === col
            )) {
                square.classList.add("possible-move");
            }

            const piece = board[row][col];

            if (piece !== EMPTY) {
                const pieceElement = document.createElement("div");

                pieceElement.classList.add("piece");

                pieceElement.classList.add(
                    piece === WHITE ? "white-piece" : "black-piece"
                );

                square.appendChild(pieceElement);
            }

            square.addEventListener("click", () => {
                handleSquareClick(row, col);
            });

            boardElement.appendChild(square);
        }
    }
}

function getPossibleMoves(row, col) {
    const moves = [];
    const direction = board[row][col] === WHITE ? -1 : 1;

    for (const dc of [-1, 1]) {
        const newRow = row + direction;
        const newCol = col + dc;

        if (
            newRow >= 0 && newRow < 8 &&
            newCol >= 0 && newCol < 8 &&
            board[newRow][newCol] === EMPTY
        ) {
            moves.push({
                row: newRow,
                col: newCol
            });
        }
    }

    return moves;
}

function handleSquareClick(row, col) {
    if (currentPlayer !== WHITE) return;

    const piece = board[row][col];

    // Clicou em uma casa de destino?
    const destination = possibleMoves.find(move =>
        move.row === row && move.col === col
    );

    if (selectedPiece && destination) {
        movePiece(row, col);
        return;
    }

    // Clicou em uma peça branca?
    if (piece === WHITE) {
        selectedPiece = { row, col };
        possibleMoves = getPossibleMoves(row, col);
    } else {
        selectedPiece = null;
        possibleMoves = [];
    }

    renderBoard();
}

function movePiece(row, col) {
    const { row: fromRow, col: fromCol } = selectedPiece;

    board[row][col] = board[fromRow][fromCol];
    board[fromRow][fromCol] = EMPTY;

    selectedPiece = null;
    possibleMoves = [];

    currentPlayer = BLACK;

    statusElement.textContent = "Vez das pretas";

    renderBoard();

    // Temporariamente não existe agente conectado.
}

function newGame() {
    createInitialBoard();

    selectedPiece = null;
    possibleMoves = [];
    currentPlayer = WHITE;

    statusElement.textContent = "Sua vez: brancas";

    renderBoard();
}

document.getElementById("new-game").addEventListener("click", newGame);

newGame();
