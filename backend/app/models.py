"""
Pydantic models for request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional


# ── Request Models ──────────────────────────────────────────────────────────

class CreateGameRequest(BaseModel):
    """Request body for POST /api/games. All fields are optional."""

    fen: Optional[str] = Field(
        default=None,
        description="Optional FEN string for a custom starting position",
    )


class MakeMoveRequest(BaseModel):
    """Request body for POST /api/games/{game_id}/move."""

    from_square: str = Field(
        ...,
        description="Source square in algebraic notation (e.g., 'e2')",
        pattern=r"^[a-h][1-8]$",
    )
    to_square: str = Field(
        ...,
        description="Target square in algebraic notation (e.g., 'e4')",
        pattern=r"^[a-h][1-8]$",
    )
    promotion: Optional[str] = Field(
        default=None,
        description="Promotion piece: 'q', 'r', 'b', or 'n'",
        pattern=r"^[qrbn]$",
    )


class CheckPromotionRequest(BaseModel):
    """Request body for POST /api/games/{game_id}/check-promotion."""

    from_square: str = Field(..., pattern=r"^[a-h][1-8]$")
    to_square: str = Field(..., pattern=r"^[a-h][1-8]$")


# ── Response Models ─────────────────────────────────────────────────────────

class MoveInfo(BaseModel):
    """A single entry in a game's move history, as returned inside GameState."""

    move_number: int
    color: str
    san: str
    uci: str
    from_square: str
    to_square: str


class LegalMove(BaseModel):
    """A single legal move, as returned by GET /api/games/{game_id}/legal-moves."""

    from_square: str
    to_square: str
    san: str
    uci: str
    is_capture: bool
    is_castling: bool
    is_promotion: bool


class LastMove(BaseModel):
    """The most recently played move, embedded in GameState."""

    from_square: str
    to_square: str
    uci: str


class CapturedPieces(BaseModel):
    """Pieces captured by each side. 'white' = pieces captured *by* White."""

    white: list[str] = Field(default_factory=list)
    black: list[str] = Field(default_factory=list)


class GameState(BaseModel):
    """Full game state returned by most read and write endpoints."""

    game_id: str
    fen: str
    turn: str
    is_check: bool
    is_checkmate: bool
    is_stalemate: bool
    is_game_over: bool
    game_over_reason: Optional[str] = None
    legal_moves: list[dict]
    move_history: list[dict]
    captured_pieces: dict
    last_move: Optional[dict] = None
    fullmove_number: int = 1


class MoveResponse(BaseModel):
    """Response for POST /api/games/{game_id}/move and POST /api/games/{game_id}/undo."""

    valid: bool
    game_state: Optional[GameState] = None
    error: Optional[str] = None
    move_san: Optional[str] = None


class PromotionCheckResponse(BaseModel):
    """Response for POST /api/games/{game_id}/check-promotion."""

    is_promotion: bool


class ErrorResponse(BaseModel):
    """Standard error body returned by FastAPI on 4xx/5xx responses."""

    detail: str
