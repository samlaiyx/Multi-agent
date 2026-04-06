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

from service import OrchestratorService


class TestOrchestratorService(unittest.TestCase):
    def test_create_and_run_job(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            service = OrchestratorService(Path(tmp))
            job = service.create_job(title="svc", objective="demo", mode="mock")
            finished = service.run_job(job["job_id"])
            self.assertEqual(finished["status"], "DONE")
            self.assertIn("report", finished["artifacts"])
            self.assertEqual(finished["artifacts"]["report"]["review_outcome"], "approved")


if __name__ == "__main__":
    unittest.main()
