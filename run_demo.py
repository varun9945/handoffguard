from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.workflow import run_case


def main() -> None:
    parser = argparse.ArgumentParser(description="Turn incident notes into an evidence-grounded handoff.")
    parser.add_argument("notes", nargs="?", help="Incident notes; omit to use examples/demo.txt")
    args = parser.parse_args()
    notes = args.notes or Path("examples/demo.txt").read_text(encoding="utf-8")
    print(json.dumps(run_case({"id": "demo", "notes": notes}, include_trace=True), indent=2))


if __name__ == "__main__":
    main()
