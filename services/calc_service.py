"""Invoke the calc-binary via subprocess for damage calculations."""
from __future__ import annotations

import json
import subprocess
import shutil
from pathlib import Path

_CALC_BINARY = Path(__file__).parent.parent / "bin" / "0necrit-calc.exe"


def calculate_moves(
    attacker: dict,
    defender: dict,
    moves: list[dict],
    field: dict | None = None,
) -> list[dict]:
    """Calculate damage ranges for a list of moves.

    Args:
        attacker: AllyPokemon-like dict with species, stats, item, ability, etc.
        defender: RivalPokemon-like dict with species, stats, etc.
        moves: List of {move, target} dicts.
        field: Field dict with weather, terrain, side conditions.

    Returns:
        Same list with damage_range, ohko_probability, twohko_probability added.
    """
    if _CALC_BINARY.exists():
        return _call_binary(attacker, defender, moves, field)
    # Fallback: try bun via npm script
    bun = shutil.which("bun")
    if bun:
        return _call_bun(bun, attacker, defender, moves, field)
    # No calc available, return moves without damage data
    return moves


def _call_binary(attacker, defender, moves, field) -> list[dict]:
    payload = {
        "gen": 9,
        "field": field or {},
        "attacker": attacker,
        "defender": defender,
        "available_moves": moves,
    }
    result = subprocess.run(
        [str(_CALC_BINARY)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        timeout=10,
    )
    if result.returncode != 0:
        return moves
    try:
        output = json.loads(result.stdout)
        return output.get("available_moves", moves)
    except json.JSONDecodeError:
        return moves


def _call_bun(bun_path, attacker, defender, moves, field) -> list[dict]:
    payload = {
        "gen": 9,
        "field": field or {},
        "attacker": attacker,
        "defender": defender,
        "available_moves": moves,
    }
    adapter = str(Path(__file__).parent.parent / "bin" / "adapter.ts")
    result = subprocess.run(
        [bun_path, "run", adapter],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        timeout=15,
    )
    if result.returncode != 0:
        return moves
    try:
        output = json.loads(result.stdout)
        return output.get("available_moves", moves)
    except json.JSONDecodeError:
        return moves
