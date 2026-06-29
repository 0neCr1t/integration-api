"""Convert API GameState schemas to poke_engine State objects."""
from __future__ import annotations

import math
import json
from pathlib import Path

from poke_engine import State, Side, Pokemon, Move, SideConditions

from schemas.game_state import AllyPokemon, RivalPokemon, Field as FieldSchema, Boosts

# Load base stats
_BASE_STATS_PATH = Path(__file__).parent.parent / "base_stats.json"
with open(_BASE_STATS_PATH) as _f:
    BASE_STATS = json.load(_f)

_FALLBACK = {"hp": 80, "atk": 80, "def": 80, "spa": 80, "spd": 80, "spe": 80}


def _get_bs(species: str) -> dict:
    key = species.lower().replace("-", "").replace(" ", "").replace("'", "")
    return BASE_STATS.get(key, _FALLBACK)


def _hp(base: int, ev: int = 0, level: int = 50) -> int:
    return math.floor((2 * base + 31 + math.floor(ev / 4)) * level / 100) + level + 10


def _stat(base: int, ev: int = 0, level: int = 50, nature: float = 1.0) -> int:
    return math.floor(
        (math.floor((2 * base + 31 + math.floor(ev / 4)) * level / 100) + 5) * nature
    )


_STATUS_MAP = {
    "brn": "burn", "slp": "sleep", "par": "paralyze", "frz": "freeze",
    "tox": "toxic", "psn": "poison", "none": "none", "": "none",
}

_NATURE_MULTIPLIERS = {
    "lonely": ("atk", "def"), "adamant": ("atk", "spa"),
    "naughty": ("atk", "spd"), "brave": ("atk", "spe"),
    "bold": ("def", "atk"), "impish": ("def", "spa"),
    "lax": ("def", "spd"), "relaxed": ("def", "spe"),
    "modest": ("spa", "atk"), "mild": ("spa", "def"),
    "rash": ("spa", "spd"), "quiet": ("spa", "spe"),
    "calm": ("spd", "atk"), "gentle": ("spd", "def"),
    "careful": ("spd", "spa"), "sassy": ("spd", "spe"),
    "timid": ("spe", "atk"), "hasty": ("spe", "def"),
    "jolly": ("spe", "spa"), "naive": ("spe", "spd"),
}


def _get_nature_mult(nature: str | None, stat: str) -> float:
    if not nature:
        return 1.0
    entry = _NATURE_MULTIPLIERS.get(nature.lower())
    if not entry:
        return 1.0
    boost_stat, reduce_stat = entry
    if stat == boost_stat:
        return 1.1
    if stat == reduce_stat:
        return 0.9
    return 1.0


def _map_status(s: str | None) -> str:
    if not s:
        return "none"
    return _STATUS_MAP.get(s.lower().strip(), s.lower().strip())


def _ally_to_pokemon(p: AllyPokemon) -> Pokemon:
    bs = _get_bs(p.species)
    evs_obj = p.evs if p.evs else type(p.evs)()
    ev_tuple = (
        getattr(evs_obj, "hp", 0), getattr(evs_obj, "atk", 0),
        getattr(evs_obj, "def_", 0), getattr(evs_obj, "spa", 0),
        getattr(evs_obj, "spd", 0), getattr(evs_obj, "spe", 0),
    )

    return Pokemon(
        id=p.species.lower().replace(" ", ""),
        level=p.level,
        types=("normal", "typeless"),
        base_types=("normal", "typeless"),
        hp=p.hp_current,
        maxhp=p.hp_max,
        ability=p.ability if p.ability != "unknown" else "none",
        base_ability="",
        item=p.item if p.item != "unknown" else "none",
        nature=p.nature or "serious",
        evs=ev_tuple,
        attack=_stat(bs["atk"], ev_tuple[1], p.level, _get_nature_mult(p.nature, "atk")),
        defense=_stat(bs["def"], ev_tuple[2], p.level, _get_nature_mult(p.nature, "def")),
        special_attack=_stat(bs["spa"], ev_tuple[3], p.level, _get_nature_mult(p.nature, "spa")),
        special_defense=_stat(bs["spd"], ev_tuple[4], p.level, _get_nature_mult(p.nature, "spd")),
        speed=_stat(bs["spe"], ev_tuple[5], p.level, _get_nature_mult(p.nature, "spe")),
        status=_map_status(p.status),
        moves=[Move(id=m.lower().replace(" ", "").replace("-", ""), pp=32) for m in p.moves if m],
        attack_boost=p.boosts.atk,
        defense_boost=p.boosts.def_,
        special_attack_boost=p.boosts.spa,
        special_defense_boost=p.boosts.spd,
        speed_boost=p.boosts.spe,
        terastallized=p.terastallized,
        tera_type=p.tera_type or "typeless",
    )


def _rival_to_pokemon(p: RivalPokemon) -> Pokemon:
    bs = _get_bs(p.species)
    evs_obj = p.evs if p.evs else type(p.evs)()
    ev_tuple = (
        getattr(evs_obj, "hp", 0), getattr(evs_obj, "atk", 0),
        getattr(evs_obj, "def_", 0), getattr(evs_obj, "spa", 0),
        getattr(evs_obj, "spd", 0), getattr(evs_obj, "spe", 0),
    )

    hp_val = p.hp_current or p.hp_max or 100
    hp_max_val = p.hp_max or hp_val

    return Pokemon(
        id=p.species.lower().replace(" ", ""),
        level=p.level,
        types=("normal", "typeless"),
        base_types=("normal", "typeless"),
        hp=hp_val,
        maxhp=hp_max_val,
        ability=p.ability if p.ability != "unknown" else "none",
        base_ability="",
        item=p.item if p.item != "unknown" else "none",
        nature=p.nature or "serious",
        evs=ev_tuple,
        attack=_stat(bs["atk"], ev_tuple[1], p.level, _get_nature_mult(p.nature, "atk")),
        defense=_stat(bs["def"], ev_tuple[2], p.level, _get_nature_mult(p.nature, "def")),
        special_attack=_stat(bs["spa"], ev_tuple[3], p.level, _get_nature_mult(p.nature, "spa")),
        special_defense=_stat(bs["spd"], ev_tuple[4], p.level, _get_nature_mult(p.nature, "spd")),
        speed=_stat(bs["spe"], ev_tuple[5], p.level, _get_nature_mult(p.nature, "spe")),
        status=_map_status(p.status),
        moves=[Move(id=m.lower().replace(" ", "").replace("-", ""), pp=32) for m in p.moves_seen if m],
        attack_boost=p.boosts.atk,
        defense_boost=p.boosts.def_,
        special_attack_boost=p.boosts.spa,
        special_defense_boost=p.boosts.spd,
        speed_boost=p.boosts.spe,
    )


def game_state_to_engine(state: GameState) -> State:
    """Convert the API GameState to a poke_engine.State."""
    from schemas.game_state import GameState as GS
    ally = state.ally
    rival = state.rival
    field = state.field

    ally_pokemon = [_ally_to_pokemon(a) for a in ally.active]
    rival_pokemon = [_rival_to_pokemon(r) for r in rival.active]

    # Add bench
    for a in ally.team:
        if not any(p.id == a.species.lower().replace(" ", "") for p in ally_pokemon):
            ally_pokemon.append(_ally_to_pokemon(a))
    for r in rival.team_seen:
        if not any(p.id == r.species.lower().replace(" ", "") for p in rival_pokemon):
            rival_pokemon.append(_rival_to_pokemon(r))

    while len(ally_pokemon) < 6:
        ally_pokemon.append(Pokemon(id="none", hp=0, maxhp=1, types=("normal", "typeless")))
    while len(rival_pokemon) < 6:
        rival_pokemon.append(Pokemon(id="none", hp=0, maxhp=1, types=("normal", "typeless")))

    ally_active_count = min(len(ally.active), 2)
    rival_active_count = min(len(rival.active), 2)

    sc1_kwargs = {}
    sc2_kwargs = {}
    if field.tailwind_ally:
        sc1_kwargs["tailwind"] = 1
    if field.tailwind_rival:
        sc2_kwargs["tailwind"] = 1
    if field.is_reflect_rival:
        sc2_kwargs["reflect"] = 1
    if field.is_light_screen_rival:
        sc2_kwargs["light_screen"] = 1
    if field.spikes_rival:
        sc2_kwargs["spikes"] = field.spikes_rival
    if field.stealth_rock_rival:
        sc2_kwargs["stealth_rock"] = 1

    side_one = Side(
        pokemon=ally_pokemon,
        active_indices=[str(i) for i in range(max(ally_active_count, 1))],
        side_conditions=SideConditions(**sc1_kwargs),
    )
    side_two = Side(
        pokemon=rival_pokemon,
        active_indices=[str(i) for i in range(max(rival_active_count, 1))],
        side_conditions=SideConditions(**sc2_kwargs),
    )

    _TERRAIN_MAP = {
        "grassy": "grassyterrain", "electric": "electricterrain",
        "misty": "mistyterrain", "psychic": "psychicterrain",
    }
    terrain = field.terrain or "none"
    terrain = _TERRAIN_MAP.get(terrain.lower(), terrain.lower() if terrain != "none" else "none")

    return State(
        side_one=side_one,
        side_two=side_two,
        weather=(field.weather or "none").lower(),
        terrain=terrain,
        trick_room=field.trick_room,
    )
