from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    # Run shared module tests
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "shared" / "tests")], check=True)

    # Run solution tests
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "solutions")], check=True)

    print("all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
