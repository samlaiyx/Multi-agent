from __future__ import annotations

import argparse
from pathlib import Path
from pprint import pprint
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.protocol import TaskSpec
from event_orchestrator import EventDrivenOrchestrator


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="mock", choices=["mock", "real"])
    args = parser.parse_args()

    workspace = Path(__file__).resolve().parent / "runtime"
    task = TaskSpec(
        title="demo-event-driven",
        objective="Demonstrate an event-driven supervisor around Claude and Codex.",
        constraints=["state machine required", "tests required", "review required"],
        acceptance_criteria=["events recorded", "report generated"],
    )
    result = EventDrivenOrchestrator(workspace=workspace, mode=args.mode).run(task)
    print("[02 EVENT] done")
    pprint(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
