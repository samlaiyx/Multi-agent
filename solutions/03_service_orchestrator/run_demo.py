from __future__ import annotations

from pathlib import Path
from pprint import pprint
import sys

ROOT = Path(__file__).resolve().parents[2]
MODULE_DIR = Path(__file__).resolve().parent
for p in [str(ROOT), str(MODULE_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from service import OrchestratorService


def main() -> int:
    workspace = Path(__file__).resolve().parent / "runtime"
    service = OrchestratorService(workspace)
    job = service.create_job(
        title="demo-service",
        objective="Demonstrate the local service orchestrator with Claude planning and Codex execution.",
        mode="mock",
    )
    finished = service.run_job(job["job_id"])
    print("[03 SERVICE] done")
    pprint(finished)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
