from __future__ import annotations

import argparse
from pathlib import Path
from pprint import pprint
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.protocol import TaskSpec
from mvp_orchestrator import FileBusOrchestrator


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="mock", choices=["mock", "real"])
    args = parser.parse_args()

    workspace = Path(__file__).resolve().parent / "runtime"
    task = TaskSpec(
        title="demo-mvp",
        objective="Demonstrate the smallest Claude/Codex collaboration loop.",
        constraints=["minimal change", "tests required", "review required"],
        acceptance_criteria=["plan exists", "execution exists", "review exists", "report exists"],
    )
    result = FileBusOrchestrator(workspace=workspace, mode=args.mode).run(task)
    print("[01 MVP] done")
    pprint(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
