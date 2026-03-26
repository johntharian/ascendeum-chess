"""
Game API Router — All chess game endpoints.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.models import (
    CreateGameRequest,
    MakeMoveRequest,
    CheckPromotionRequest,
    GameState,
    MoveResponse,
    PromotionCheckResponse,
)
from app.game_manager import game_manager
from app.chess_engine import (
    get_board_state,
    get_legal_moves,
    make_move,
    undo_move,
    create_board,
    is_promotion_move,
)

router = APIRouter(prefix="/api/games", tags=["games"])


def _get_board_or_404(game_id: str):
    """Retrieve a game's board or raise an HTTP 404 if it does not exist.

    Args:
        game_id: UUID string identifying the game.

    Returns:
        The chess.Board for the requested game.

    Raises:
        HTTPException: 404 if no game with the given ID exists.
    """
    board = game_manager.get_game_board(game_id)
    if board is None:
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found")
    return board


def _build_game_state(game_id: str, board) -> dict:
    """Build a complete game state response dict, including the game_id.

    Args:
        game_id: UUID string to attach to the state.
        board: The current board to serialise.

    Returns:
        Full board state dict from get_board_state() with 'game_id' added.
    """
    state = get_board_state(board)
    state["game_id"] = game_id
    return state


@router.post("", response_model=GameState)
async def create_game(request: CreateGameRequest = None):
    """Create a new chess game.

    Args:
        request: Optional body with a 'fen' field for a custom starting position.
            If omitted or fen is null, the standard starting position is used.

    Returns:
        GameState for the newly created game, including its generated game_id.
    """
    fen = request.fen if request else None
    game_id, state = game_manager.create_game(fen)
    return state


@router.get("/{game_id}", response_model=GameState)
async def get_game(game_id: str):
    """Get the current state of a game.

    Args:
        game_id: Path parameter — UUID of the game to retrieve.

    Returns:
        Current GameState for the game.

    Raises:
        HTTPException: 404 if the game does not exist.
    """
    board = _get_board_or_404(game_id)
    return _build_game_state(game_id, board)


@router.post("/{game_id}/move", response_model=MoveResponse)
async def make_game_move(game_id: str, request: MakeMoveRequest):
    """Make a move in a game.

    Args:
        game_id: Path parameter — UUID of the target game.
        request: Body containing 'from_square', 'to_square', and optional
            'promotion' (one of "q", "r", "b", "n").

    Returns:
        MoveResponse with 'valid' True and updated GameState on success,
        or 'valid' False with an 'error' message on failure.

    Raises:
        HTTPException: 404 if the game does not exist.
    """
    board = _get_board_or_404(game_id)

    result = make_move(board, request.from_square, request.to_square, request.promotion)

    if result["valid"]:
        game_manager.save_game(game_id, board)
        result["game_state"]["game_id"] = game_id

    return result


@router.post("/{game_id}/undo", response_model=MoveResponse)
async def undo_game_move(game_id: str):
    """Undo the last move in a game.

    Args:
        game_id: Path parameter — UUID of the target game.

    Returns:
        MoveResponse with 'valid' True and the reverted GameState on success,
        or 'valid' False with an 'error' message if there are no moves to undo.

    Raises:
        HTTPException: 404 if the game does not exist.
    """
    board = _get_board_or_404(game_id)

    result = undo_move(board)

    if result["valid"]:
        game_manager.save_game(game_id, board)
        result["game_state"]["game_id"] = game_id

    return result


@router.post("/{game_id}/reset", response_model=GameState)
async def reset_game(game_id: str):
    """Reset a game to the standard starting position.

    The game_id is preserved; only the board state is replaced.

    Args:
        game_id: Path parameter — UUID of the game to reset.

    Returns:
        Fresh GameState from the standard starting position.

    Raises:
        HTTPException: 404 if the game does not exist.
    """
    _get_board_or_404(game_id)  # Verify game exists

    board = create_board()
    game_manager.save_game(game_id, board)
    return _build_game_state(game_id, board)


@router.get("/{game_id}/legal-moves")
async def get_game_legal_moves(
    game_id: str,
    square: Optional[str] = Query(None, pattern=r"^[a-h][1-8]$"),
):
    """Get legal moves for a game, optionally filtered by source square.

    Args:
        game_id: Path parameter — UUID of the game.
        square: Optional query parameter — algebraic square name (e.g. "e2").
            When provided, only moves originating from that square are returned.

    Returns:
        Dict with a single key 'legal_moves' containing a list of move dicts
        (see get_legal_moves() in chess_engine.py for the dict structure).

    Raises:
        HTTPException: 404 if the game does not exist.
    """
    board = _get_board_or_404(game_id)
    moves = get_legal_moves(board, square)
    return {"legal_moves": moves}


@router.post("/{game_id}/check-promotion", response_model=PromotionCheckResponse)
async def check_promotion(game_id: str, request: CheckPromotionRequest):
    """Check if a move from one square to another would be a pawn promotion.

    Args:
        game_id: Path parameter — UUID of the game.
        request: Body containing 'from_square' and 'to_square'.

    Returns:
        PromotionCheckResponse with 'is_promotion' True if the move is a
        pawn promotion, False otherwise.

    Raises:
        HTTPException: 404 if the game does not exist.
    """
    board = _get_board_or_404(game_id)
    return {"is_promotion": is_promotion_move(board, request.from_square, request.to_square)}


@router.delete("/{game_id}")
async def delete_game(game_id: str):
    """Delete a game permanently.

    Args:
        game_id: Path parameter — UUID of the game to delete.

    Returns:
        Dict with key 'detail' set to "Game deleted" on success.

    Raises:
        HTTPException: 404 if the game does not exist.
    """
    if not game_manager.delete_game(game_id):
        raise HTTPException(status_code=404, detail=f"Game {game_id} not found")
    return {"detail": "Game deleted"}
