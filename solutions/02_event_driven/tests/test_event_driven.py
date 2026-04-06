from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
MODULE_DIR = Path(__file__).resolve().parents[1]
for p in [str(ROOT), str(MODULE_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from shared.protocol import TaskSpec
from event_orchestrator import EventDrivenOrchestrator


class TestEventDrivenOrchestrator(unittest.TestCase):
    def test_state_progression(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = EventDrivenOrchestrator(workspace=Path(tmp), mode="mock").run(
                TaskSpec(title="event", objective="demo", constraints=[], acceptance_criteria=[])
            )
            states = [event["state"] for event in result["events"]]
            self.assertEqual(states, ["NEW", "PLANNED", "EXECUTING", "REVIEWING", "DONE"])
            self.assertEqual(result["report"]["review_outcome"], "approved")


if __name__ == "__main__":
    unittest.main()
