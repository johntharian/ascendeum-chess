import { useEffect, useRef } from 'react';
import './MoveHistory.css';

export default function MoveHistory({ moveHistory = [] }) {
  const scrollRef = useRef(null);

  // Auto-scroll to the latest move
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [moveHistory.length]);

  // Group moves into pairs (white + black)
  const movePairs = [];
  for (let i = 0; i < moveHistory.length; i += 2) {
    movePairs.push({
      number: moveHistory[i].move_number,
      white: moveHistory[i],
      black: moveHistory[i + 1] || null,
    });
  }

  const lastMoveIndex = moveHistory.length - 1;

  return (
    <div className="move-history" id="move-history">
      <div className="move-history-header">
        <span className="history-icon">📋</span>
        <span>Move History</span>
        <span className="move-count">{moveHistory.length} moves</span>
      </div>

      <div className="move-history-list" ref={scrollRef}>
        {movePairs.length === 0 ? (
          <div className="no-moves">
            <span className="no-moves-icon">♟</span>
            <span>No moves yet. White to play.</span>
          </div>
        ) : (
          movePairs.map((pair, i) => (
            <div key={pair.number} className="move-pair" style={{ animationDelay: `${i * 0.02}s` }}>
              <span className="move-number">{pair.number}.</span>
              <span
                className={`move-san white-move ${
                  pair.white && (i * 2 === lastMoveIndex) ? 'last-move' : ''
                }`}
              >
                {pair.white?.san || ''}
              </span>
              <span
                className={`move-san black-move ${
                  pair.black && (i * 2 + 1 === lastMoveIndex) ? 'last-move' : ''
                }`}
              >
                {pair.black?.san || ''}
              </span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
