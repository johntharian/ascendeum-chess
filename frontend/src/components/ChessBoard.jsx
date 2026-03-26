import { useState, useCallback } from 'react';
import { Chessboard } from 'react-chessboard';
import './ChessBoard.css';

export default function ChessBoard({
  fen,
  onPieceDrop,
  lastMove,
  isCheck,
  checkSquare,
  legalMoves,
  boardOrientation = 'white',
  isGameOver,
}) {
  const [selectedSquare, setSelectedSquare] = useState(null);
  const [highlightedMoves, setHighlightedMoves] = useState({});
  const [shaking, setShaking] = useState(false);

  // Build square styles
  const squareStyles = {};

  if (lastMove) {
    squareStyles[lastMove.from_square] = { background: 'rgba(245, 158, 11, 0.35)' };
    squareStyles[lastMove.to_square] = { background: 'rgba(245, 158, 11, 0.35)' };
  }

  if (selectedSquare) {
    squareStyles[selectedSquare] = { background: 'rgba(16, 185, 129, 0.45)' };
  }

  Object.keys(highlightedMoves).forEach((sq) => {
    const isCapture = highlightedMoves[sq];
    squareStyles[sq] = {
      background: isCapture
        ? 'radial-gradient(circle, transparent 55%, rgba(16, 185, 129, 0.45) 56%)'
        : 'radial-gradient(circle, rgba(16, 185, 129, 0.4) 22%, transparent 23%)',
      cursor: 'pointer',
    };
  });

  if (isCheck && checkSquare) {
    squareStyles[checkSquare] = {
      ...squareStyles[checkSquare],
      background:
        'radial-gradient(circle, rgba(239, 68, 68, 0.8) 0%, rgba(239, 68, 68, 0.3) 60%, transparent 70%)',
    };
  }

  const handleSquareClick = useCallback(
    ({ square }) => {
      if (isGameOver) return;

      // If a target square is already highlighted, treat click as a move
      if (selectedSquare && highlightedMoves[square] !== undefined) {
        onPieceDrop(selectedSquare, square);
        setSelectedSquare(null);
        setHighlightedMoves({});
        return;
      }

      const movesFromSquare = legalMoves?.filter((m) => m.from_square === square) || [];
      if (movesFromSquare.length > 0) {
        setSelectedSquare(square);
        const moves = {};
        movesFromSquare.forEach((m) => { moves[m.to_square] = m.is_capture; });
        setHighlightedMoves(moves);
      } else {
        setSelectedSquare(null);
        setHighlightedMoves({});
      }
    },
    [selectedSquare, highlightedMoves, legalMoves, onPieceDrop, isGameOver]
  );

  const handlePieceDrop = useCallback(
    ({ piece, sourceSquare, targetSquare }) => {
      if (isGameOver) return false;
      setSelectedSquare(null);
      setHighlightedMoves({});
      const result = onPieceDrop(sourceSquare, targetSquare, piece);
      if (result === false) {
        setShaking(true);
        setTimeout(() => setShaking(false), 500);
      }
      return result !== false;
    },
    [onPieceDrop, isGameOver]
  );

  const handlePieceDrag = useCallback(
    ({ square }) => {
      if (isGameOver) return;
      const movesFromSquare = legalMoves?.filter((m) => m.from_square === square) || [];
      const moves = {};
      movesFromSquare.forEach((m) => { moves[m.to_square] = m.is_capture; });
      setSelectedSquare(square);
      setHighlightedMoves(moves);
    },
    [legalMoves, isGameOver]
  );

  return (
    <div
      className={`chessboard-wrapper ${shaking ? 'shake' : ''}`}
      id="chess-board"
      onMouseLeave={() => {
        // Clear drag highlights when cursor leaves the board
        setTimeout(() => {
          setSelectedSquare(null);
          setHighlightedMoves({});
        }, 150);
      }}
    >
      <Chessboard
        options={{
          id: 'main-board',
          position: fen,
          boardOrientation,
          squareStyles,
          boardStyle: {
            borderRadius: '8px',
            boxShadow: '0 8px 40px rgba(0, 0, 0, 0.6)',
          },
          darkSquareStyle: { backgroundColor: '#7b6b4f' },
          lightSquareStyle: { backgroundColor: '#e8dcc8' },
          dropSquareStyle: { boxShadow: 'inset 0 0 1px 6px rgba(16, 185, 129, 0.5)' },
          animationDurationInMs: 200,
          onSquareClick: handleSquareClick,
          onPieceDrop: handlePieceDrop,
          onPieceDrag: handlePieceDrag,
        }}
      />
    </div>
  );
}
