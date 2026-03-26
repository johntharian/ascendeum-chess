import { useState, useCallback, useEffect } from 'react';
import ChessBoard from './components/ChessBoard';
import GameInfo from './components/GameInfo';
import MoveHistory from './components/MoveHistory';
import GameControls from './components/GameControls';
import { createGame, makeMove, undoMove, resetGame } from './api/gameApi';
import './App.css';

function App() {
  const [gameState, setGameState] = useState(null);
  const [gameId, setGameId] = useState(null);
  const [boardOrientation, setBoardOrientation] = useState('white');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Initialize a new game on mount
  const initGame = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const state = await createGame();
      setGameId(state.game_id);
      setGameState(state);
    } catch (err) {
      console.error('Failed to create game:', err);
      setError('Failed to connect to the chess server. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    initGame();
  }, [initGame]);

  // Handle piece drop (move)
  const handlePieceDrop = useCallback(
    async (sourceSquare, targetSquare, piece) => {
      if (!gameId || gameState?.is_game_over) return false;

      try {
        // Check if this is a promotion move
        let promotion = null;
        if (piece && (piece[1] === 'P' || piece[1] === 'p')) {
          const targetRank = targetSquare[1];
          if (targetRank === '8' || targetRank === '1') {
            // Check with backend if this is actually a pawn promotion
            try {
              const promoCheck = await checkPromotion(gameId, sourceSquare, targetSquare);
              if (promoCheck.is_promotion) {
                promotion = 'q'; // Default to queen promotion
              }
            } catch {
              // If check fails, try the move anyway
            }
          }
        }

        const result = await makeMove(gameId, sourceSquare, targetSquare, promotion);

        if (result.valid) {
          setGameState(result.game_state);
          return true;
        } else {
          console.log('Invalid move:', result.error);
          return false;
        }
      } catch (err) {
        console.error('Move failed:', err);
        return false;
      }
    },
    [gameId, gameState]
  );

  // Handle undo
  const handleUndo = useCallback(async () => {
    if (!gameId) return;
    try {
      const result = await undoMove(gameId);
      if (result.valid) {
        setGameState(result.game_state);
      }
    } catch (err) {
      console.error('Undo failed:', err);
    }
  }, [gameId]);

  // Handle reset
  const handleReset = useCallback(async () => {
    if (!gameId) return;
    try {
      const state = await resetGame(gameId);
      setGameState(state);
    } catch (err) {
      console.error('Reset failed:', err);
    }
  }, [gameId]);

  // Handle new game
  const handleNewGame = useCallback(async () => {
    await initGame();
    setBoardOrientation('white');
  }, [initGame]);

  // Flip board
  const handleFlipBoard = useCallback(() => {
    setBoardOrientation((prev) => (prev === 'white' ? 'black' : 'white'));
  }, []);

  // Find king square if in check
  const findKingSquare = useCallback(() => {
    if (!gameState?.is_check) return null;
    // Parse FEN to find the king that's in check
    const fen = gameState.fen;
    const rows = fen.split(' ')[0].split('/');
    const kingChar = gameState.turn === 'white' ? 'K' : 'k';

    for (let row = 0; row < 8; row++) {
      let col = 0;
      for (const char of rows[row]) {
        if (char >= '1' && char <= '8') {
          col += parseInt(char);
        } else {
          if (char === kingChar) {
            const file = String.fromCharCode(97 + col); // a-h
            const rank = 8 - row; // 1-8
            return `${file}${rank}`;
          }
          col++;
        }
      }
    }
    return null;
  }, [gameState]);

  // Loading state
  if (loading) {
    return (
      <div className="app-loading">
        <div className="loading-spinner" />
        <span>Starting game...</span>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <div className="app-error">
        <span className="error-icon">⚠️</span>
        <h2>Connection Error</h2>
        <p>{error}</p>
        <button className="retry-btn" onClick={initGame}>
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="app" id="chess-app">
      <header className="app-header">
        <div className="logo">
          <span className="logo-icon">♔</span>
          <h1 className="logo-text">Chess</h1>
        </div>
        <span className="header-tagline">Server-side chess engine</span>
      </header>

      <main className="app-main">
        <div className="board-section">
          <ChessBoard
            fen={gameState?.fen}
            onPieceDrop={handlePieceDrop}
            lastMove={gameState?.last_move}
            isCheck={gameState?.is_check}
            checkSquare={findKingSquare()}
            legalMoves={gameState?.legal_moves}
            boardOrientation={boardOrientation}
            isGameOver={gameState?.is_game_over}
            />
        </div>

        <aside className="side-panel">
          <GameInfo gameState={gameState} />

          <MoveHistory moveHistory={gameState?.move_history || []} />

          <GameControls
            onNewGame={handleNewGame}
            onUndo={handleUndo}
            onReset={handleReset}
            onFlipBoard={handleFlipBoard}
            canUndo={gameState?.move_history?.length > 0}
            isGameOver={gameState?.is_game_over}
          />
        </aside>
      </main>
    </div>
  );
}

export default App;
