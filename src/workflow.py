from __future__ import annotations

import argparse
import re
from dataclasses import dataclass

from .common import SEVERITIES, STATUSES, dump_jsonl, load_jsonl, sentence_split


ACTION_RE = re.compile(r"\b(?:todo|next|need(?:s)? to|will|should|restart|rollback|disable|rotate|page|check|verify|monitor)\b", re.I)
RISKY_RE = re.compile(r"\b(?:restart|rollback|disable|delete|drop|rotate|revoke|failover)\b", re.I)
NEGATED_RE = re.compile(r"\b(?:do not|don't|not yet|avoid)\b", re.I)


@dataclass
class Claim:
    value: str
    evidence: str
    index: int


def context_agent(notes: str) -> dict:
    """Extract candidate claims while retaining their source sentence."""
    sentences = sentence_split(notes)
    claims: dict[str, list[Claim]] = {k: [] for k in ("severity", "status", "owner", "service")}
    actions = []
    for i, sentence in enumerate(sentences):
        upper = sentence.upper()
        for severity in SEVERITIES:
            if re.search(rf"\b{severity}\b", upper):
                claims["severity"].append(Claim(severity, sentence, i))
        for status in STATUSES:
            if re.search(rf"\b{status}\b", sentence, re.I):
                claims["status"].append(Claim(status, sentence, i))
        for pattern in (r"(?:owner|on-call|assigned to)\s*[:=]?\s*([A-Z][\w-]+)", r"([A-Z][\w-]+)\s+(?:owns|is on-call)"):
            match = re.search(pattern, sentence, re.I)
            if match:
                claims["owner"].append(Claim(match.group(1), sentence, i))
                break
        match = re.search(r"(?:service|system)\s*[:=]?\s*([\w-]+)", sentence, re.I)
        if match:
            claims["service"].append(Claim(match.group(1), sentence, i))
        if ACTION_RE.search(sentence) and not NEGATED_RE.search(sentence):
            owner = None
            owner_match = re.search(r"(?:owner|by|assigned to)\s*[:=]?\s*([A-Z][\w-]+)", sentence, re.I)
            if owner_match:
                owner = owner_match.group(1)
            actions.append({"action": sentence, "owner": owner, "source_index": i})
    return {"sentences": sentences, "claims": claims, "actions": actions}


def resolution_agent(context: dict) -> dict:
    """Prefer the latest explicit claim and surface disagreement rather than hiding it."""
    selected = {}
    warnings = []
    evidence = []
    for field, candidates in context["claims"].items():
        if not candidates:
            selected[field] = None
            continue
        winner = candidates[-1]
        selected[field] = winner.value
        evidence.append({"field": field, "value": winner.value, "quote": winner.evidence})
        distinct = {c.value.lower() for c in candidates}
        if len(distinct) > 1:
            warnings.append(f"conflicting_{field}")
    selected["warnings"] = warnings
    selected["evidence"] = evidence
    return selected


def safety_agent(context: dict, resolved: dict) -> list[dict]:
    """Add explicit controls for consequential actions and fill an owner when known."""
    output = []
    for item in context["actions"][:4]:
        action = item["action"]
        output.append({
            "action": action,
            "owner": item["owner"] or resolved.get("owner"),
            "approval_required": bool(RISKY_RE.search(action)),
        })
    return output


def verification_agent(result: dict) -> dict:
    """Reject unsupported certainty and flag fields that need a human."""
    warnings = list(result["warnings"])
    if not result.get("severity"):
        warnings.append("missing_severity")
    if not result.get("owner"):
        warnings.append("missing_owner")
    if not result.get("service"):
        warnings.append("missing_service")
    if any(a["approval_required"] for a in result["next_actions"]):
        warnings.append("human_approval_required")
    result["warnings"] = sorted(set(warnings))
    result["ready_for_handoff"] = not any(w.startswith("missing_") for w in warnings)
    return result


def run_case(case: dict, include_trace: bool = False) -> dict:
    context = context_agent(case["notes"])
    resolved = resolution_agent(context)
    result = {
        "id": case["id"],
        **{k: resolved[k] for k in ("severity", "status", "owner", "service")},
        "next_actions": safety_agent(context, resolved),
        "warnings": resolved["warnings"],
        "evidence": resolved["evidence"],
    }
    result = verification_agent(result)
    if include_trace:
        result["trajectory"] = [
            {"agent": "context", "output": {"claim_counts": {k: len(v) for k, v in context["claims"].items()}, "action_count": len(context["actions"])}},
            {"agent": "resolution", "output": resolved},
            {"agent": "safety", "output": result["next_actions"]},
            {"agent": "verification", "output": {"warnings": result["warnings"], "ready_for_handoff": result["ready_for_handoff"]}},
        ]
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/cases.jsonl")
    parser.add_argument("--output", default="runs/agent.jsonl")
    parser.add_argument("--traces", action="store_true")
    args = parser.parse_args()
    dump_jsonl(args.output, [run_case(c, args.traces) for c in load_jsonl(args.input)])


if __name__ == "__main__":
    main()
