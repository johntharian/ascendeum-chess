import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

export async function createGame(fen = null) {
  const { data } = await api.post('/games', { fen });
  return data;
}

export async function getGameState(gameId) {
  const { data } = await api.get(`/games/${gameId}`);
  return data;
}

export async function makeMove(gameId, fromSquare, toSquare, promotion = null) {
  const { data } = await api.post(`/games/${gameId}/move`, {
    from_square: fromSquare,
    to_square: toSquare,
    promotion,
  });
  return data;
}

export async function undoMove(gameId) {
  const { data } = await api.post(`/games/${gameId}/undo`);
  return data;
}

export async function resetGame(gameId) {
  const { data } = await api.post(`/games/${gameId}/reset`);
  return data;
}

export async function getLegalMoves(gameId, square = null) {
  const params = square ? { square } : {};
  const { data } = await api.get(`/games/${gameId}/legal-moves`, { params });
  return data;
}

export async function checkPromotion(gameId, fromSquare, toSquare) {
  const { data } = await api.post(`/games/${gameId}/check-promotion`, {
    from_square: fromSquare,
    to_square: toSquare,
  });
  return data;
}
