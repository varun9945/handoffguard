from __future__ import annotations

import argparse
import json
from pathlib import Path

from .common import load_jsonl, normalize


FIELDS = ("severity", "status", "owner", "service")


def eq(a, b) -> bool:
    if a is None or b is None:
        return a is b
    return normalize(str(a)) == normalize(str(b))


def evaluate(predictions: list[dict], cases: list[dict]) -> dict:
    by_id = {p["id"]: p for p in predictions}
    field_hits = field_total = 0
    conflict_hits = conflict_total = 0
    approval_hits = approval_total = 0
    case_scores = []
    for case in cases:
        pred, gold = by_id[case["id"]], case["gold"]
        hits = sum(eq(pred.get(f), gold.get(f)) for f in FIELDS)
        field_hits += hits
        field_total += len(FIELDS)
        expected_conflicts = set(gold.get("conflicts", []))
        predicted_conflicts = {w.removeprefix("conflicting_") for w in pred.get("warnings", []) if w.startswith("conflicting_")}
        conflict_hits += len(expected_conflicts & predicted_conflicts)
        conflict_total += len(expected_conflicts)
        expected_approval = gold.get("approval_required", False)
        predicted_approval = any(a.get("approval_required") for a in pred.get("next_actions", []))
        if expected_approval:
            approval_total += 1
            approval_hits += int(predicted_approval)
        case_scores.append({"id": case["id"], "field_accuracy": hits / len(FIELDS), "conflicts_found": sorted(expected_conflicts & predicted_conflicts), "approval_correct": (not expected_approval) or predicted_approval})
    field_accuracy = field_hits / field_total
    conflict_recall = conflict_hits / conflict_total if conflict_total else 1.0
    approval_recall = approval_hits / approval_total if approval_total else 1.0
    primary = (field_accuracy + conflict_recall + approval_recall) / 3
    return {"primary_score": round(primary * 100, 1), "field_accuracy": round(field_accuracy * 100, 1), "conflict_recall": round(conflict_recall * 100, 1), "approval_recall": round(approval_recall * 100, 1), "cases": len(cases), "details": case_scores}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="data/cases.jsonl")
    parser.add_argument("--baseline", default="runs/baseline.jsonl")
    parser.add_argument("--agent", default="runs/agent.jsonl")
    parser.add_argument("--output", default="runs/results.json")
    args = parser.parse_args()
    cases = load_jsonl(args.cases)
    results = {"baseline": evaluate(load_jsonl(args.baseline), cases), "agent": evaluate(load_jsonl(args.agent), cases)}
    results["change_points"] = round(results["agent"]["primary_score"] - results["baseline"]["primary_score"], 1)
    target = Path(args.output); target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
