#!/usr/bin/env python3
"""JSON-based state management for agent tasks.

Handles persistent state across agent restarts/crashes.
"""

import json
import os
from datetime import datetime
from pathlib import Path


class StateManager:
    """Manages heartbeat state with atomic writes."""

    def __init__(self, state_path=None):
        if state_path is None:
            workspace = Path(__file__).parent.parent
            state_path = workspace / "memory" / "heartbeat-state.json"
        self.state_path = Path(state_path)
        self.state_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self):
        """Load state from disk or return default."""
        if not self.state_path.exists():
            return self._default_state()
        try:
            with open(self.state_path) as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load state: {e}")
            return self._default_state()

    def save(self, state):
        """Atomically save state to disk."""
        # Write to temp file first (atomic)
        temp_path = self.state_path.with_suffix('.tmp')
        with open(temp_path, 'w') as f:
            json.dump(state, f, indent=2)
        # Atomic rename
        temp_path.replace(self.state_path)
        return True

    def next_direction(self):
        """Get next direction in rotation and update state."""
        state = self.load()
        directions = state.get("directions", ["更聰明", "更多技能", "信頼", "謀生"])
        current = state.get("currentIndex", 0)

        next_idx = (current + 1) % len(directions)
        direction = directions[next_idx]

        state["currentIndex"] = next_idx
        return direction, state

    def record_completion(self, direction, task):
        """Record completed task with timestamp."""
        state = self.load()
        state["lastCompleted"] = {
            "direction": direction,
            "task": task,
            "completedAt": datetime.utcnow().isoformat() + "Z"
        }

        history = state.get("history", [])
        history.insert(0, {
            "time": datetime.utcnow().isoformat() + "Z",
            "direction": direction,
            "task": task
        })
        # Keep last 50 entries
        state["history"] = history[:50]

        self.save(state)
        return state

    def _default_state(self):
        """Create fresh default state."""
        return {
            "directions": ["更聰明", "更多技能", "信頼", "謀生"],
            "currentIndex": 0,
            "lastCompleted": None,
            "history": []
        }


if __name__ == "__main__":
    # Test
    sm = StateManager()
    direction, state = sm.next_direction()
    print(f"Next direction: {direction}")
    sm.record_completion(direction, "Test task")
    print("State updated")
