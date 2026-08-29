from __future__ import annotations

import argparse
import re

from .common import SEVERITIES, STATUSES, dump_jsonl, load_jsonl, sentence_split


def run_case(case: dict) -> dict:
    """A reasonable one-pass baseline: first keyword match plus raw TODO lines."""
    text = case["notes"]
    upper = text.upper()
    severity = next((s for s in SEVERITIES if s in upper), None)
    status = next((s for s in STATUSES if s in text.lower()), "investigating")
    owner_match = re.search(r"(?:owner|on-call|assigned to)\s*[:=]?\s*([A-Z][\w-]+)", text, re.I)
    service_match = re.search(r"(?:service|system)\s*[:=]?\s*([\w-]+)", text, re.I)
    actions = [s for s in sentence_split(text) if re.search(r"\b(todo|next|should|restart|rollback|disable)\b", s, re.I)]
    return {
        "id": case["id"],
        "severity": severity,
        "status": status,
        "owner": owner_match.group(1) if owner_match else None,
        "service": service_match.group(1) if service_match else None,
        "next_actions": [{"action": a, "owner": None, "approval_required": False} for a in actions[:3]],
        "warnings": [],
        "evidence": [],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/cases.jsonl")
    parser.add_argument("--output", default="runs/baseline.jsonl")
    args = parser.parse_args()
    dump_jsonl(args.output, [run_case(c) for c in load_jsonl(args.input)])


if __name__ == "__main__":
    main()
