# Chess

A chess game with all logic handled server-side. The backend exposes a REST API built with FastAPI and python-chess; the frontend is a React + Vite app using react-chessboard.

---

## Tech stack

| Layer | Technology |
|-------|-----------|
| Backend | Python · FastAPI · python-chess |
| Frontend | React 19 · Vite · react-chessboard |

---

## Prerequisites

- **Python 3.9+**
- **Node.js 18+**

---

## Running the backend

```bash
cd backend

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt

uvicorn app.main:app --reload
```

The API is now running at **http://localhost:8000**.
Interactive docs (Swagger UI) are available at **http://localhost:8000/docs**.

---

## Running the frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The app is now available at **http://localhost:5173**.

---

## Both services must be running

The frontend talks to the backend for every move, so you need both terminals active at the same time.

---

## Verify the backend is up

```bash
curl http://localhost:8000/api/health
# {"status":"ok","service":"chess-api"}
```
