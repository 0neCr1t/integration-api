from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Boosts(BaseModel):
    atk: int = 0
    def_: int = Field(default=0, alias="def")
    spa: int = 0
    spd: int = 0
    spe: int = 0

    model_config = {"populate_by_name": True}


class EVs(BaseModel):
    hp: int = 0
    atk: int = 0
    def_: int = Field(default=0, alias="def")
    spa: int = 0
    spd: int = 0
    spe: int = 0

    model_config = {"populate_by_name": True}


Weather = Literal["sun", "rain", "sand", "hail", "snow", "unknown", None]
Terrain = Literal["electric", "grassy", "misty", "psychic", None]
Status = Literal["brn", "par", "slp", "frz", "psn", "tox", None]


class Field(BaseModel):
    weather: Weather = None
    terrain: Terrain = None
    trick_room: bool = False
    tailwind_ally: bool = False
    tailwind_rival: bool = False
    game_type: str = "Doubles"
    is_reflect_rival: bool = False
    is_light_screen_rival: bool = False
    is_aurora_veil_rival: bool = False
    spikes_rival: int = 0
    stealth_rock_rival: bool = False


class PartialPokemon(BaseModel):
    species: str
    hp_percent: float | None = None
    hp_current: int | None = None
    hp_max: int | None = None
    status: Status = None
    boosts: Boosts = Field(default_factory=Boosts)
    item: str = "unknown"
    ability: str = "unknown"
    moves_seen: list[str] = Field(default_factory=list)
    moves_unknown: int = 0
    nature: str | None = None
    evs: EVs | None = None
    level: int = 50


class FullPokemon(PartialPokemon):
    hp_current: int = 0
    hp_max: int = 100
    item: str = "unknown"
    ability: str = "unknown"
    moves: list[str] = Field(default_factory=list)
    nature: str = "unknown"
    evs: EVs = Field(default_factory=EVs)
    level: int = 50
    tera_type: str | None = None
    terastallized: bool = False
