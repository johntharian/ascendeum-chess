import './GameInfo.css';

const PIECE_SYMBOLS = {
  pawn: '♟',
  knight: '♞',
  bishop: '♝',
  rook: '♜',
  queen: '♛',
  king: '♚',
};

const PIECE_VALUES = {
  pawn: 1,
  knight: 3,
  bishop: 3,
  rook: 5,
  queen: 9,
};

// Sort pieces by value (highest first)
function sortPieces(pieces) {
  return [...pieces].sort((a, b) => (PIECE_VALUES[b] || 0) - (PIECE_VALUES[a] || 0));
}

function getMaterialAdvantage(capturedPieces) {
  const whiteValue = (capturedPieces?.white || []).reduce((sum, p) => sum + (PIECE_VALUES[p] || 0), 0);
  const blackValue = (capturedPieces?.black || []).reduce((sum, p) => sum + (PIECE_VALUES[p] || 0), 0);
  return whiteValue - blackValue;
}

export default function GameInfo({ gameState }) {
  if (!gameState) return null;

  const {
    turn,
    is_check,
    is_checkmate,
    is_stalemate,
    is_game_over,
    game_over_reason,
    captured_pieces,
    fullmove_number,
  } = gameState;

  const materialAdv = getMaterialAdvantage(captured_pieces);

  return (
    <div className="game-info" id="game-info">
      {/* Turn Indicator */}
      <div className="info-section">
        <div className="turn-indicator">
          <div className={`turn-dot ${turn}`}>
            <div className="turn-dot-inner" />
          </div>
          <div className="turn-text">
            <span className="turn-label">
              {is_game_over ? 'Game Over' : 'Current Turn'}
            </span>
            <span className="turn-color">
              {is_game_over
                ? game_over_reason
                : `${turn === 'white' ? 'White' : 'Black'} to move`}
            </span>
          </div>
        </div>
        <div className="move-counter">
          Move {fullmove_number || 1}
        </div>
      </div>

      {/* Status Alerts */}
      {is_check && !is_checkmate && (
        <div className="status-alert check" id="check-alert">
          <span className="alert-icon">⚠</span>
          <span>Check!</span>
        </div>
      )}

      {is_checkmate && (
        <div className="status-alert checkmate" id="checkmate-alert">
          <span className="alert-icon">👑</span>
          <span>{turn === 'white' ? 'Black' : 'White'} wins by checkmate!</span>
        </div>
      )}

      {is_stalemate && (
        <div className="status-alert stalemate" id="stalemate-alert">
          <span className="alert-icon">🤝</span>
          <span>Stalemate — Draw</span>
        </div>
      )}

      {is_game_over && !is_checkmate && !is_stalemate && (
        <div className="status-alert draw" id="draw-alert">
          <span className="alert-icon">🤝</span>
          <span>{game_over_reason || 'Draw'}</span>
        </div>
      )}

      {/* Captured Pieces */}
      <div className="info-section">
        <div className="captured-group">
          <div className="captured-label">
            <span className="color-indicator white-indicator" />
            White captures
            {materialAdv > 0 && <span className="material-adv">+{materialAdv}</span>}
          </div>
          <div className="captured-pieces">
            {captured_pieces?.white?.length > 0
              ? sortPieces(captured_pieces.white).map((piece, i) => (
                  <span key={i} className="captured-piece black-piece">
                    {PIECE_SYMBOLS[piece]}
                  </span>
                ))
              : <span className="no-captures">—</span>}
          </div>
        </div>

        <div className="captured-group">
          <div className="captured-label">
            <span className="color-indicator black-indicator" />
            Black captures
            {materialAdv < 0 && <span className="material-adv">+{Math.abs(materialAdv)}</span>}
          </div>
          <div className="captured-pieces">
            {captured_pieces?.black?.length > 0
              ? sortPieces(captured_pieces.black).map((piece, i) => (
                  <span key={i} className="captured-piece white-piece">
                    {PIECE_SYMBOLS[piece]}
                  </span>
                ))
              : <span className="no-captures">—</span>}
          </div>
        </div>
      </div>
    </div>
  );
}
