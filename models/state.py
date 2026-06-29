from __future__ import annotations

from pydantic import BaseModel

from models.battle import Field as BattleField
from models.battle import FullPokemon, PartialPokemon


class Side(BaseModel):
    active: list[FullPokemon] = []
    team: list[FullPokemon] = []


class RivalSide(BaseModel):
    active: list[PartialPokemon] = []
    team_seen: list[PartialPokemon] = []


class AvailableMove(BaseModel):
    move: str
    target: str = "rival_left"
    damage_range: list[int] | None = None
    ohko_probability: float | None = None
    twohko_probability: float | None = None
    hits_ally: bool = False


class GameState(BaseModel):
    gen: int = 9
    format: str = "vgc2025"
    turn: int = 0
    field: BattleField = BattleField()
    ally: Side = Side()
    rival: RivalSide = RivalSide()
    available_moves: list[list[AvailableMove]] = []
    moves_this_turn: list[dict] = []  # {player, slot, move, target}


class Action(BaseModel):
    slot: int
    type: str = "move"
    move: str | None = None
    target: str | None = None
    switch_to: str | None = None


class Decision(BaseModel):
    actions: list[Action] = []
    confidence: float = 0.0


class TrainingSample(BaseModel):
    state: GameState
    decision: Decision | None = None
    replay_id: str = ""
    turn_number: int = 0
    result: str | None = None
