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

from shared.protocol import TaskSpec, read_json
from mvp_orchestrator import FileBusOrchestrator


class TestFileBusOrchestrator(unittest.TestCase):
    def test_run_generates_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            task = TaskSpec(title="t", objective="demo", constraints=["tests"], acceptance_criteria=["done"])
            report = FileBusOrchestrator(workspace=workspace, mode="mock").run(task)

            self.assertEqual(report["review_outcome"], "approved")
            for name in ["task.json", "plan.json", "result.json", "verdict.json", "report.json"]:
                self.assertTrue((workspace / name).exists(), name)

            verdict = read_json(workspace / "verdict.json")
            self.assertTrue(verdict["approved"])


if __name__ == "__main__":
    unittest.main()
