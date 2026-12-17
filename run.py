"""Run the whole report. Add --download to fetch new FDIC data first."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import checks  # noqa: E402
import download  # noqa: E402
import load  # noqa: E402
import report  # noqa: E402
import status  # noqa: E402

if __name__ == "__main__":
    if "--download" in sys.argv:
        download.main()
    for step in (load, checks, status, report):
        print(f"\n== {step.__name__}")
        step.main()
