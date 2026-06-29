"""MCTS decision making via poke-engine."""
from __future__ import annotations

from poke_engine import State, monte_carlo_tree_search

from schemas.game_state import Action, Decision


def decide_mcts(state: State, duration_ms: int = 500) -> Decision:
    """Run MCTS search and return the best decision."""
    result = monte_carlo_tree_search(state, duration_ms)

    if not result.side_one:
        return Decision(actions=[Action(slot=0, type="move", move="struggle")], confidence=0.0)

    # Find best move for side_one
    best = max(result.side_one, key=lambda r: r.visits)
    total_visits = sum(r.visits for r in result.side_one)
    confidence = best.visits / total_visits if total_visits > 0 else 0.0

    # Parse combined action string (e.g. "move,1;switch p3" in doubles)
    action_str = best.move_choice
    sub_actions = action_str.split(";") if ";" in action_str else [action_str]

    actions = []
    for slot_idx, sub in enumerate(sub_actions):
        sub = sub.strip()
        if sub.lower() == "none" or not sub:
            actions.append(Action(slot=slot_idx, type="move", move=None))
        elif sub.startswith("switch"):
            parts = sub.split()
            switch_to = parts[1] if len(parts) > 1 else "unknown"
            actions.append(Action(slot=slot_idx, type="switch", switch_to=switch_to))
        else:
            # Parse "move_name,target_slot"
            target = "rival_left"
            move_name = sub
            if "," in sub:
                parts = sub.split(",")
                move_name = parts[0].strip()
                target_slot = parts[1].strip() if len(parts) > 1 else "0"
                target = f"rival_{'left' if target_slot == '0' else 'right'}"
            actions.append(Action(slot=slot_idx, type="move", move=move_name, target=target))

    return Decision(actions=actions, confidence=round(confidence, 4))
