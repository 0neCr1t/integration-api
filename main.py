"""0neCr1t Integration API — FastAPI application.

Usage:
  cd integration-api
  uvicorn main:app --reload --port 8000
"""
from fastapi import FastAPI

from routers import decide, enrich
from schemas.game_state import HealthResponse

app = FastAPI(title="0neCr1t API", version="0.1.0")

app.include_router(decide.router)
app.include_router(enrich.router)


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", version="0.1.0")
