from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMOS = [
    ROOT / "solutions/01_mvp_file_bus/run_demo.py",
    ROOT / "solutions/02_event_driven/run_demo.py",
    ROOT / "solutions/03_service_orchestrator/run_demo.py",
    ROOT / "solutions/04_dag_orchestrator/run_demo.py",
]


def main() -> int:
    for demo in DEMOS:
        print(f"\n>>> running demo: {demo.relative_to(ROOT)}")
        subprocess.run([sys.executable, str(demo)], check=True)
    print("\nall demos passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
