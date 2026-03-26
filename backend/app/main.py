"""
Chess Game — FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.games import router as games_router

app = FastAPI(
    title="Chess Game API",
    description="Backend API for a chess game. All game logic is handled server-side.",
    version="1.0.0",
)

# CORS — allow the Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(games_router)


@app.get("/api/health")
async def health_check():
    """Health check endpoint for liveness probes and uptime monitors.

    Returns:
        Dict with keys:
            - status (str): Always "ok" when the service is running.
            - service (str): Always "chess-api".
    """
    return {"status": "ok", "service": "chess-api"}
