"""POST /api/v1/decide — get the best move decision from the engine."""
from fastapi import APIRouter

from schemas.game_state import GameStateRequest, Decision
from services.state_mapper import game_state_to_engine
from services.engine_service import decide_mcts

router = APIRouter()


@router.post("/api/v1/decide", response_model=Decision)
def decide(request: GameStateRequest, duration_ms: int = 500):
    """Run MCTS on the game state and return the best decision.

    Query params:
        duration_ms: MCTS search time in milliseconds (default 500).
    """
    state = game_state_to_engine(request)
    return decide_mcts(state, duration_ms)
