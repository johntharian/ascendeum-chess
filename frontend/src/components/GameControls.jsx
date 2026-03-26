import './GameControls.css';

export default function GameControls({
  onNewGame,
  onUndo,
  onReset,
  onFlipBoard,
  canUndo,
  isGameOver,
}) {
  return (
    <div className="game-controls" id="game-controls">
      <button
        className="control-btn primary"
        onClick={onNewGame}
        id="btn-new-game"
        title="Start a new game"
      >
        <span className="btn-icon">✨</span>
        <span>New Game</span>
      </button>

      <button
        className="control-btn"
        onClick={onUndo}
        disabled={!canUndo}
        id="btn-undo"
        title="Undo last move"
      >
        <span className="btn-icon">↩</span>
        <span>Undo</span>
      </button>

      <button
        className="control-btn"
        onClick={onReset}
        disabled={!canUndo}
        id="btn-reset"
        title="Reset game to starting position"
      >
        <span className="btn-icon">🔄</span>
        <span>Reset</span>
      </button>

      <button
        className="control-btn"
        onClick={onFlipBoard}
        id="btn-flip"
        title="Flip board orientation"
      >
        <span className="btn-icon">🔃</span>
        <span>Flip</span>
      </button>
    </div>
  );
}
