"""Pydantic schemas — canonical models for the 0neCr1t API."""
from __future__ import annotations

from pydantic import BaseModel

from models.battle import Boosts, EVs, Field, PartialPokemon, FullPokemon
from models.state import (
    Side as AllySide,
    RivalSide,
    GameState,
    AvailableMove,
    Action,
    Decision,
)

# ── API-specific request/response wrappers ─────────────────────────────────

class GameStateRequest(GameState):
    """Input for /decide and /enrich endpoints. Matches scraper GameState."""
    pass


class GameStateResponse(GameState):
    """Output for /enrich: same as GameState with available_moves populated."""
    pass


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "0.1.0"


# ── Aliases for cleaner API code ──────────────────────────────────────────

AllyPokemon = FullPokemon
RivalPokemon = PartialPokemon
