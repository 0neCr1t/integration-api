"""Smoke test for the integration API - test /enrich and /decide endpoints."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_enrich():
    payload = {
        "gen": 9,
        "field": {"weather": "rain", "game_type": "Doubles"},
        "ally": {
            "active": [
                {
                    "species": "Archaludon",
                    "level": 50,
                    "hp_current": 167,
                    "hp_max": 167,
                    "ability": "Stamina",
                    "item": "Assault Vest",
                    "nature": "Modest",
                    "evs": {"hp": 252, "spa": 252, "spd": 4},
                    "moves": ["Electro Shot", "Draco Meteor", "Body Press", "Protect"],
                }
            ]
        },
        "rival": {
            "active": [
                {
                    "species": "Incineroar",
                    "level": 50,
                    "hp_current": 175,
                    "hp_max": 175,
                    "ability": "Intimidate",
                    "item": "Sitrus Berry",
                    "nature": "Careful",
                    "evs": {"hp": 252, "spd": 252, "def": 4},
                    "moves_seen": ["Fake Out", "Flare Blitz"],
                    "moves_unknown": 2,
                }
            ]
        },
    }

    r = client.post("/api/v1/enrich", json=payload)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()
    moves = data.get("available_moves", [])
    if moves:
        print(f"  Enrich: got {sum(len(slot) for slot in moves)} enriched moves")
        for slot in moves[:1]:
            for m in slot[:2]:
                print(f"    {m['move']}: damage={m.get('damage_range')} ohko={m.get('ohko_probability')}")
    else:
        print("  Enrich: no moves enriched (calc-binary may be unavailable)")


def test_decide():
    payload = {
        "gen": 9,
        "field": {},
        "ally": {
            "active": [
                {
                    "species": "Incineroar",
                    "level": 50,
                    "hp_current": 175,
                    "hp_max": 175,
                    "ability": "Intimidate",
                    "item": "Sitrus Berry",
                    "nature": "Careful",
                    "evs": {"hp": 252, "spd": 252, "def": 4},
                    "moves": ["Fake Out", "Flare Blitz", "Parting Shot", "Protect"],
                    "boosts": {"atk": 0, "def": 0, "spa": 0, "spd": 0, "spe": 0},
                },
                {
                    "species": "Rillaboom",
                    "level": 50,
                    "hp_current": 175,
                    "hp_max": 175,
                    "ability": "Grassy Surge",
                    "item": "Assault Vest",
                    "nature": "Adamant",
                    "evs": {"hp": 252, "atk": 252, "spd": 4},
                    "moves": ["Fake Out", "Grassy Glide", "Wood Hammer", "U-turn"],
                    "boosts": {"atk": 0, "def": 0, "spa": 0, "spd": 0, "spe": 0},
                },
            ]
        },
        "rival": {
            "active": [
                {
                    "species": "Tornadus",
                    "level": 50,
                    "hp_current": 155,
                    "hp_max": 155,
                    "moves_seen": ["Tailwind", "Bleakwind Storm"],
                    "moves_unknown": 2,
                    "boosts": {"atk": 0, "def": 0, "spa": 0, "spd": 0, "spe": 0},
                },
                {
                    "species": "Urshifu-Rapid-Strike",
                    "level": 50,
                    "hp_current": 175,
                    "hp_max": 175,
                    "moves_seen": ["Surging Strikes", "Close Combat"],
                    "moves_unknown": 2,
                    "boosts": {"atk": 0, "def": 0, "spa": 0, "spd": 0, "spe": 0},
                },
            ]
        },
    }

    r = client.post("/api/v1/decide", json=payload)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()
    print(f"  Decide: {len(data['actions'])} actions, confidence={data['confidence']}")
    for a in data["actions"]:
        print(f"    slot{a['slot']}: {a['type']} {a.get('move') or a.get('switch_to')}")


if __name__ == "__main__":
    print("=== Health ===")
    test_health()
    print("  OK")

    print("\n=== Enrich ===")
    test_enrich()

    print("\n=== Decide ===")
    test_decide()

    print("\nAll tests passed!")
