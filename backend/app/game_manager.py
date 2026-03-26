"""
Game Manager — Manages game state storage.

Uses an abstract GameStore interface so the storage backend can be swapped
(e.g., from in-memory to Redis or PostgreSQL) without changing any API code.
"""

import uuid
import chess
from abc import ABC, abstractmethod
from typing import Optional

from app.chess_engine import create_board, get_board_state


class GameStore(ABC):
    """Abstract interface for game persistence. Implement this to swap storage backends."""

    @abstractmethod
    def save(self, game_id: str, board: chess.Board) -> None:
        """Persist (create or overwrite) a game's board state.

        Args:
            game_id: Unique identifier for the game.
            board: The board object to store.
        """
        ...

    @abstractmethod
    def load(self, game_id: str) -> Optional[chess.Board]:
        """Load a game's board state.

        Args:
            game_id: Unique identifier for the game.

        Returns:
            The stored chess.Board, or None if the game does not exist.
        """
        ...

    @abstractmethod
    def delete(self, game_id: str) -> bool:
        """Delete a game from the store.

        Args:
            game_id: Unique identifier for the game to delete.

        Returns:
            True if the game existed and was removed; False if it was not found.
        """
        ...

    @abstractmethod
    def list_ids(self) -> list[str]:
        """Return the IDs of all stored games.

        Returns:
            List of game ID strings in no guaranteed order.
        """
        ...

    @abstractmethod
    def exists(self, game_id: str) -> bool:
        """Check whether a game with the given ID is present in the store.

        Args:
            game_id: Unique identifier for the game.

        Returns:
            True if the game exists; False otherwise.
        """
        ...


class InMemoryGameStore(GameStore):
    """Simple in-memory game store. Games are lost on server restart."""

    def __init__(self):
        """Initialise the store with an empty game dictionary.

        The internal `_games` dict maps game ID strings to chess.Board objects.
        All data is lost when the process exits.
        """
        self._games: dict[str, chess.Board] = {}

    def save(self, game_id: str, board: chess.Board) -> None:
        self._games[game_id] = board

    def load(self, game_id: str) -> Optional[chess.Board]:
        return self._games.get(game_id)

    def delete(self, game_id: str) -> bool:
        if game_id in self._games:
            del self._games[game_id]
            return True
        return False

    def list_ids(self) -> list[str]:
        return list(self._games.keys())

    def exists(self, game_id: str) -> bool:
        return game_id in self._games


class GameManager:
    """
    High-level game management. Uses a GameStore for persistence.
    
    To swap storage backends, pass a different GameStore implementation:
        manager = GameManager(store=RedisGameStore(...))
    """

    def __init__(self, store: Optional[GameStore] = None):
        """Initialise the manager with a storage backend.

        Args:
            store: A GameStore implementation to use for persistence.
                Defaults to InMemoryGameStore() if not provided.
        """
        self._store = store or InMemoryGameStore()

    def create_game(self, fen: Optional[str] = None) -> tuple[str, dict]:
        """Create a new game and persist it.

        Args:
            fen: Optional FEN string for a custom starting position.
                If None, the standard starting position is used.

        Returns:
            Tuple of (game_id, game_state) where game_id is a newly generated
            UUID string and game_state is the full board state dict (see
            get_board_state()) with 'game_id' added.
        """
        game_id = str(uuid.uuid4())
        board = create_board(fen)
        self._store.save(game_id, board)
        state = get_board_state(board)
        state["game_id"] = game_id
        return game_id, state

    def get_game_board(self, game_id: str) -> Optional[chess.Board]:
        """Get the board for a game.

        Args:
            game_id: UUID string identifying the game.

        Returns:
            The chess.Board for the game, or None if not found.
        """
        return self._store.load(game_id)

    def save_game(self, game_id: str, board: chess.Board) -> None:
        """Persist the current board state for an existing game.

        Args:
            game_id: UUID string identifying the game.
            board: The updated board to store.
        """
        self._store.save(game_id, board)

    def delete_game(self, game_id: str) -> bool:
        """Delete a game from the store.

        Args:
            game_id: UUID string identifying the game to delete.

        Returns:
            True if the game existed and was removed; False otherwise.
        """
        return self._store.delete(game_id)

    def list_games(self) -> list[str]:
        """Return all active game IDs.

        Returns:
            List of UUID strings for every game currently in the store.
        """
        return self._store.list_ids()

    def game_exists(self, game_id: str) -> bool:
        """Check if a game with the given ID exists.

        Args:
            game_id: UUID string to look up.

        Returns:
            True if the game is present in the store; False otherwise.
        """
        return self._store.exists(game_id)


# Singleton instance — used across the app via dependency injection
game_manager = GameManager()
