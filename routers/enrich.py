"""POST /api/v1/enrich — compute damage ranges for available moves."""
from fastapi import APIRouter

from schemas.game_state import GameStateRequest, GameStateResponse, AvailableMove
from services.calc_service import calculate_moves

router = APIRouter()


def _pokemon_to_dict(p) -> dict:
    """Convert a Pokemon to dict for calc-binary."""
    boosts = p.boosts.model_dump(by_alias=True)
    d = {
        "species": p.species,
        "level": getattr(p, "level", 50),
        "hp_current": getattr(p, "hp_current", None),
        "hp_max": getattr(p, "hp_max", None),
        "item": p.item or "unknown",
        "ability": p.ability or "unknown",
        "nature": p.nature,
        "boosts": {
            "atk": boosts.get("atk", 0),
            "def": boosts.get("def", 0),
            "spa": boosts.get("spa", 0),
            "spd": boosts.get("spd", 0),
            "spe": boosts.get("spe", 0),
        },
        "status": p.status,
    }
    if p.evs:
        evs = p.evs.model_dump(by_alias=True)
        d["evs"] = {"hp": evs.get("hp", 0), "atk": evs.get("atk", 0),
                     "def": evs.get("def", 0), "spa": evs.get("spa", 0),
                     "spd": evs.get("spd", 0), "spe": evs.get("spe", 0)}
    if hasattr(p, "moves") and p.moves:
        d["moves"] = p.moves
    elif hasattr(p, "moves_seen") and p.moves_seen:
        d["moves"] = p.moves_seen
    return d


@router.post("/api/v1/enrich", response_model=GameStateResponse)
def enrich(request: GameStateRequest):
    """Compute damage ranges for all attacker-defender move combinations."""
    field_dict = {
        "weather": request.field.weather,
        "terrain": request.field.terrain,
        "game_type": request.field.game_type or "Doubles",
    }

    enriched_slots: list[list[dict]] = []

    for slot_idx, attacker in enumerate(request.ally.active):
        slot_moves = []
        moves = attacker.moves if attacker.moves else []
        if not moves:
            enriched_slots.append([])
            continue

        for rival_slot_idx, defender in enumerate(request.rival.active):
            target = "rival_left" if (slot_idx + rival_slot_idx) % 2 == 0 else "rival_right"
            move_entries = [{"move": m, "target": target} for m in moves]

            enriched = calculate_moves(
                _pokemon_to_dict(attacker),
                _pokemon_to_dict(defender),
                move_entries,
                field_dict,
            )

            for entry in enriched:
                slot_moves.append(AvailableMove(
                    move=entry["move"],
                    target=entry.get("target", target),
                    damage_range=entry.get("damage_range"),
                    ohko_probability=entry.get("ohko_probability"),
                    twohko_probability=entry.get("twohko_probability"),
                ))

        enriched_slots.append(slot_moves)

    return GameStateResponse(
        gen=request.gen,
        format=request.format,
        turn=request.turn,
        field=request.field,
        ally=request.ally,
        rival=request.rival,
        available_moves=enriched_slots,
    )
