# HandoffGuard

HandoffGuard turns messy incident notes into an evidence-grounded on-call handoff. It preserves the latest operational facts, surfaces contradictions, identifies consequential actions that need approval, and refuses to mark a handoff ready when essential context is missing.

## The user and bottleneck

The intended user is an on-call engineer taking over an active incident. Handoff notes are often assembled from chat fragments and timestamped updates. A one-pass summary can silently select stale severity or status, omit the service owner, or present a restart or rollback as an ordinary task. The incoming engineer then spends time reconstructing state—or acts on an unsafe summary.

HandoffGuard produces a structured handoff with:

- current severity, status, owner, and service;
- next actions with owners;
- explicit approval gates for consequential operations;
- warnings for contradictions or missing fields; and
- source quotes for each selected fact.

## Why an agent workflow

The workflow separates four responsibilities rather than asking one pass to do everything:

1. **Context agent** extracts candidate claims and actions with source positions.
2. **Resolution agent** selects the latest explicit claim and retains disagreement as a warning.
3. **Safety agent** marks restart, rollback, disable, credential, failover, and similar actions as requiring human approval.
4. **Verification agent** checks required fields and blocks the ready state when essential context is missing.

This implementation is deliberately deterministic and standard-library-only. That keeps the benchmark reproducible, removes API cost, and makes every decision auditable. The architecture can later replace individual extractors with model calls without changing the evaluation contract.

## Quick start

Requirements: Python 3.9+ and `make` (optional). No network, credentials, packages, or private data are required.

```bash
python3 run_demo.py
python3 -m unittest discover -v
make evaluate
```

To process your own note:

```bash
python3 run_demo.py "Service: api. SEV2. Owner: Ana. Status identified. Next rollback release after approval."
```

## Measured result

The primary score is the unweighted mean of:

- current-field accuracy for severity, status, owner, and service;
- recall of known severity/status/owner/service conflicts; and
- recall of consequential actions requiring approval.

Both systems receive the same 12 synthetic cases and gold labels. The baseline uses the first matching keyword and raw TODO-like sentences; HandoffGuard uses the four-stage workflow.

| Metric | Baseline | HandoffGuard | Change |
|---|---:|---:|---:|
| Primary score | 29.9 | 100.0 | +70.1 points |
| Current-field accuracy | 89.6% | 100.0% | +10.4 points |
| Conflict recall | 0.0% | 100.0% | +100.0 points |
| Approval-gate recall | 0.0% | 100.0% | +100.0 points |

These are in-sample synthetic results. They establish that the designed cases exercise the intended failure modes; they do **not** establish performance on real incident language. The next validation step is a blinded, human-labeled set of anonymized handoffs.

Full evidence is in `runs/results.json`; per-agent trajectories are in `runs/agent.jsonl`.

## Challenging case

`INC-011` contains an early `investigating` state, a later `monitoring` state, and a conditional replica restart. The baseline keeps the stale status and provides no approval gate. HandoffGuard selects `monitoring`, reports `conflicting_status`, and requires human approval for the restart.

## Safety and scope

HandoffGuard does not execute incident actions. It only prepares a handoff. Consequential operations remain gated for an incident commander, DBA, release manager, security reviewer, or other qualified human. All submitted evaluation data are synthetic.

## Project map

- `src/baseline.py` — fair one-pass baseline
- `src/workflow.py` — four-agent workflow and trace capture
- `src/evaluate.py` — fixed scoring contract
- `data/cases.jsonl` — 12 synthetic cases with gold labels
- `runs/` — predictions, trajectories, and complete evaluation result
- `tests/` — focused behavior tests
- `REPRODUCTION.md` — clean-environment instructions
- `IMPROVEMENT_CHANGELOG.md` — experiment history and evidence
- `VIDEO_SCRIPT.md` — sub-five-minute demo plan

## Main failure mode and hot take

The main remaining failure mode is linguistic variation: deterministic patterns can miss implicit ownership, relative time, or an action described without known keywords.

**Hot take:** the most valuable “agent” in a consequential workflow is often the verifier that is allowed to say *not ready*. Better prose is less important than visible uncertainty, traceable evidence, and an enforced approval boundary.
