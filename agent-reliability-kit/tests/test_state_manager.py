#!/usr/bin/env python3
"""Tests for state_manager module."""

import unittest
import tempfile
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from state_manager import StateManager


class TestStateManager(unittest.TestCase):
    """Test state persistence."""
    
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.state_path = Path(self.temp_dir.name) / "test-state.json"
        self.sm = StateManager(self.state_path)
    
    def tearDown(self):
        self.temp_dir.cleanup()
    
    def test_default_state(self):
        """Fresh state has expected defaults."""
        state = self.sm.load()
        self.assertEqual(len(state["directions"]), 4)
        self.assertEqual(state["currentIndex"], 0)
        self.assertIsNone(state["lastCompleted"])
    
    def test_save_and_load(self):
        """State persists to disk."""
        state = self.sm.load()
        state["currentIndex"] = 2
        self.sm.save(state)
        
        # Load fresh
        sm2 = StateManager(self.state_path)
        loaded = sm2.load()
        self.assertEqual(loaded["currentIndex"], 2)
    
    def test_record_completion(self):
        """Recording adds to history."""
        self.sm.record_completion("謀生", "Built product")
        state = self.sm.load()
        
        self.assertIsNotNone(state["lastCompleted"])
        self.assertEqual(state["lastCompleted"]["direction"], "謀生")
        self.assertEqual(len(state["history"]), 1)
    
    def test_history_limit(self):
        """History capped at 50 entries."""
        for i in range(55):
            self.sm.record_completion("謀生", f"Task {i}")
        
        state = self.sm.load()
        self.assertEqual(len(state["history"]), 50)
        # Most recent first
        self.assertEqual(state["history"][0]["task"], "Task 54")


if __name__ == "__main__":
    unittest.main()
