"""
Chess Engine — All chess logic lives here.
Wraps python-chess to provide a clean interface for the API layer.
"""

import chess
from typing import Optional


def create_board(fen: Optional[str] = None) -> chess.Board:
    """Create a new chess board, optionally from a FEN string.

    Args:
        fen: A valid FEN string representing the desired position.
            If None, the standard starting position is used.

    Returns:
        A chess.Board initialised to the given position.
    """
    if fen:
        return chess.Board(fen)
    return chess.Board()


def get_board_state(board: chess.Board) -> dict:
    """Get the complete state of the board as a serializable dict.

    Args:
        board: The board to serialise.

    Returns:
        Dict containing:
            - fen (str): Current FEN string.
            - turn (str): "white" or "black".
            - is_check (bool): Whether the side to move is in check.
            - is_checkmate (bool): Whether the position is checkmate.
            - is_stalemate (bool): Whether the position is stalemate.
            - is_game_over (bool): Whether the game has ended for any reason.
            - game_over_reason (str | None): Human-readable reason, or None.
            - legal_moves (list[dict]): All legal moves; see get_legal_moves().
            - move_history (list[dict]): Full move history; see get_move_history().
            - captured_pieces (dict): Pieces captured by each side; see get_captured_pieces().
            - last_move (dict | None): Most recent move; see _get_last_move().
            - fullmove_number (int): Current full-move counter (starts at 1).
    """
    return {
        "fen": board.fen(),
        "turn": "white" if board.turn == chess.WHITE else "black",
        "is_check": board.is_check(),
        "is_checkmate": board.is_checkmate(),
        "is_stalemate": board.is_stalemate(),
        "is_game_over": board.is_game_over(),
        "game_over_reason": _get_game_over_reason(board),
        "legal_moves": get_legal_moves(board),
        "move_history": get_move_history(board),
        "captured_pieces": get_captured_pieces(board),
        "last_move": _get_last_move(board),
        "fullmove_number": board.fullmove_number,
    }


def get_legal_moves(board: chess.Board, square: Optional[str] = None) -> list[dict]:
    """Get all legal moves, optionally filtered to a single source square.

    Args:
        board: The current board position.
        square: Algebraic square name to filter by (e.g. "e2").
            If None, all legal moves are returned.

    Returns:
        List of dicts, each containing:
            - from_square (str): Source square, e.g. "e2".
            - to_square (str): Destination square, e.g. "e4".
            - san (str): Standard Algebraic Notation, e.g. "e4".
            - uci (str): UCI string, e.g. "e2e4".
            - is_capture (bool): True if the move captures a piece.
            - is_castling (bool): True if the move is a castling move.
            - is_promotion (bool): True if a pawn promotion piece was specified.
    """
    moves = []
    for move in board.legal_moves:
        from_sq = chess.square_name(move.from_square)
        to_sq = chess.square_name(move.to_square)

        if square and from_sq != square:
            continue

        # We need to get the SAN before pushing the move
        san = board.san(move)

        moves.append({
            "from_square": from_sq,
            "to_square": to_sq,
            "san": san,
            "uci": move.uci(),
            "is_capture": board.is_capture(move),
            "is_castling": board.is_castling(move),
            "is_promotion": move.promotion is not None,
        })

    return moves


def make_move(board: chess.Board, from_square: str, to_square: str, promotion: Optional[str] = None) -> dict:
    """
    Validate and apply a move. Returns a result dict with validity and updated state.
    
    Args:
        board: The current board state
        from_square: Source square (e.g., "e2")
        to_square: Target square (e.g., "e4")
        promotion: Promotion piece letter (e.g., "q", "r", "b", "n") or None
    
    Returns:
        Dict containing:
            - valid (bool): True if the move was legal and applied.
            - error (str | None): Human-readable error message, or None on success.
            - game_state (dict | None): Full board state after the move (see
                get_board_state()), or None if the move was invalid.
            - move_san (str | None): SAN representation of the move, or None if invalid.
    """
    try:
        from_sq = chess.parse_square(from_square)
        to_sq = chess.parse_square(to_square)
    except ValueError:
        return {"valid": False, "error": "Invalid square name", "game_state": None}

    # Build the move
    promo_piece = None
    if promotion:
        promo_map = {"q": chess.QUEEN, "r": chess.ROOK, "b": chess.BISHOP, "n": chess.KNIGHT}
        promo_piece = promo_map.get(promotion.lower())
        if promo_piece is None:
            return {"valid": False, "error": f"Invalid promotion piece: {promotion}", "game_state": None}

    move = chess.Move(from_sq, to_sq, promotion=promo_piece)

    # +2,+1 
    # +1,+2
    # -2,-1
    # -1,-2

    # Check if the move is legal
    if move not in board.legal_moves:        
        if piece.PieceType == chess.ROOK:
            from_positions = from_square.split("")
            from_horizontal = from_positions[0]
            from_vertical = from_positions[1]

            to_positions = to_square.split("")
            to_horizontal = to_positions[0]
            to_vertical = to_positions[1]

            if from_vertical + 2 == to_vertical or from_vertical - 2 == to_vertical or from_vertical + 1 == to_vertical or from_vertical - 1 == to_vertical:
                if from_horizontal + 1 == to_horizontal or from_horizontal - 1 == to_horizontal or from_horizontal + 2 == to_horizontal or from_horizontal - 2 == to_horizontal:
                    return {"valid": True, "error": None, "game_state": get_board_state(board), "move_san": san}
            

            return {"valid": False, "error": "Illegal move", "game_state": None}

    # Get SAN before pushing (needs to be done before the move is applied)
    san = board.san(move)

    # Apply the move
    board.push(move)

    return {
        "valid": True,
        "error": None,
        "game_state": get_board_state(board),
        "move_san": san,
    }


def undo_move(board: chess.Board) -> dict:
    """Undo the last move, mutating the board in place.

    Args:
        board: The board to revert. The most recent move is popped from its
            move stack if one exists.

    Returns:
        Dict containing:
            - valid (bool): True if a move was successfully undone.
            - error (str | None): "No moves to undo" when the stack is empty,
                otherwise None.
            - game_state (dict | None): Full board state after the undo (see
                get_board_state()), or None if no move was undone.
    """
    if not board.move_stack:
        return {"valid": False, "error": "No moves to undo", "game_state": None}

    board.pop()
    return {
        "valid": True,
        "error": None,
        "game_state": get_board_state(board),
    }


def get_move_history(board: chess.Board) -> list[dict]:
    """Get the full move history in SAN notation.

    SAN requires the board to be in the position *before* each move, so this
    function replays the entire move stack from the root position on a
    temporary copy of the board rather than reading SAN from the stack directly.

    Args:
        board: The board whose move history to retrieve.

    Returns:
        Ordered list of dicts, one per half-move (ply), each containing:
            - move_number (int): Full-move number (1-based, increments after Black moves).
            - color (str): "white" or "black".
            - san (str): Standard Algebraic Notation for the move.
            - uci (str): UCI string, e.g. "e2e4".
            - from_square (str): Source square, e.g. "e2".
            - to_square (str): Destination square, e.g. "e4".
    """
    history = []
    temp_board = board.copy()

    # Replay all moves from the beginning to get SAN notation
    moves = list(temp_board.move_stack)
    temp_board.reset()

    # If the board was initialized from a custom FEN, we need the root
    if board.chess960 or board.fen() != chess.STARTING_FEN:
        temp_board = chess.Board(board.root().fen())

    for i, move in enumerate(moves):
        san = temp_board.san(move)
        move_number = (i // 2) + 1
        color = "white" if i % 2 == 0 else "black"
        history.append({
            "move_number": move_number,
            "color": color,
            "san": san,
            "uci": move.uci(),
            "from_square": chess.square_name(move.from_square),
            "to_square": chess.square_name(move.to_square),
        })
        temp_board.push(move)

    return history


def get_captured_pieces(board: chess.Board) -> dict:
    """Calculate which pieces have been captured by replaying the move stack.

    python-chess does not maintain a captured-piece list natively, so this
    function replays every move from the root position on a temporary board,
    recording any piece that occupied the destination square before each push.

    Key naming convention: "white" means pieces captured *by* White (i.e.
    formerly Black pieces), and "black" means pieces captured *by* Black.

    Args:
        board: The board whose move stack to replay.

    Returns:
        Dict with two keys:
            - white (list[str]): Names of pieces captured by White, e.g. ["pawn", "bishop"].
            - black (list[str]): Names of pieces captured by Black.
    """
    captured = {"white": [], "black": []}  # white = captured BY white (black pieces), etc.

    temp_board = chess.Board(board.root().fen()) if board.move_stack else chess.Board()

    for move in board.move_stack:
        if temp_board.is_capture(move):
            captured_piece = temp_board.piece_at(move.to_square)
            # En passant: the captured piece is not on the target square
            if captured_piece is None and temp_board.is_en_passant(move):
                captured_piece = chess.Piece(chess.PAWN, not temp_board.turn)

            if captured_piece:
                piece_name = chess.piece_name(captured_piece.piece_type)
                if captured_piece.color == chess.WHITE:
                    captured["black"].append(piece_name)  # Black captured a white piece
                else:
                    captured["white"].append(piece_name)  # White captured a black piece

        temp_board.push(move)

    return captured


def get_piece_at(board: chess.Board, square_name: str) -> Optional[dict]:
    """Get information about the piece on a given square.

    Args:
        board: The board to query.
        square_name: Algebraic square name, e.g. "e4".

    Returns:
        Dict with keys:
            - type (str): Piece type name, e.g. "pawn", "knight".
            - color (str): "white" or "black".
            - symbol (str): Single-character piece symbol (uppercase = White),
                e.g. "P", "n".
        Returns None if the square is empty or the square name is invalid.
    """
    try:
        square = chess.parse_square(square_name)
    except ValueError:
        return None

    piece = board.piece_at(square)
    if piece is None:
        return None

    return {
        "type": chess.piece_name(piece.piece_type),
        "color": "white" if piece.color == chess.WHITE else "black",
        "symbol": piece.symbol(),
    }


def is_promotion_move(board: chess.Board, from_square: str, to_square: str) -> bool:
    """Check if a move would be a pawn promotion.

    A move is considered a promotion if at least one legal move with the same
    source and destination squares carries a promotion piece. This covers all
    four promotion choices (Q, R, B, N) without the caller needing to specify one.

    Args:
        board: The current board position.
        from_square: Source square in algebraic notation, e.g. "e7".
        to_square: Destination square in algebraic notation, e.g. "e8".

    Returns:
        True if the move results in a pawn promotion; False otherwise, including
        when either square name is invalid.
    """
    try:
        from_sq = chess.parse_square(from_square)
        to_sq = chess.parse_square(to_square)
    except ValueError:
        return False

    # Check if any legal move from this square to the target is a promotion
    for move in board.legal_moves:
        if move.from_square == from_sq and move.to_square == to_sq and move.promotion is not None:
            return True
    return False


def _get_last_move(board: chess.Board) -> Optional[dict]:
    """Get the last move made, if any.

    Args:
        board: The board to inspect.

    Returns:
        Dict with keys 'from_square' (str), 'to_square' (str), and 'uci' (str),
        or None if no moves have been made yet.
    """
    if not board.move_stack:
        return None

    move = board.peek()
    return {
        "from_square": chess.square_name(move.from_square),
        "to_square": chess.square_name(move.to_square),
        "uci": move.uci(),
    }


def _get_game_over_reason(board: chess.Board) -> Optional[str]:
    """Determine the reason the game is over, if applicable.

    Args:
        board: The board to inspect.

    Returns:
        One of the following strings if the game has ended, otherwise None:
            - "Checkmate — White wins"
            - "Checkmate — Black wins"
            - "Stalemate — Draw"
            - "Insufficient material — Draw"
            - "Fifty-move rule — Draw"
            - "Threefold repetition — Draw"
            - "Game over" (fallback for any other terminal state)
    """
    if not board.is_game_over():
        return None

    if board.is_checkmate():
        winner = "Black" if board.turn == chess.WHITE else "White"
        return f"Checkmate — {winner} wins"
    if board.is_stalemate():
        return "Stalemate — Draw"
    if board.is_insufficient_material():
        return "Insufficient material — Draw"
    if board.is_fifty_moves():
        return "Fifty-move rule — Draw"
    if board.is_repetition():
        return "Threefold repetition — Draw"

    return "Game over"
