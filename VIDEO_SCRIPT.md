# Solution video script (approximately 4 minutes)

## 0:00–0:35 — Problem

“An incoming on-call engineer often receives incident notes assembled from chat fragments. The severity may have changed, the status may be stale, and a restart or rollback may appear without an approval boundary. HandoffGuard turns those notes into an evidence-grounded, safety-gated handoff.”

Show `examples/demo.txt`.

## 0:35–1:05 — Baseline

Show `src/baseline.py`. Explain that it selects the first keyword and collects TODO-like sentences—a reasonable basic parser. Run:

```bash
python3 -m src.baseline
```

Point out that first-match logic keeps stale values and does not recognize approval needs.

## 1:05–2:15 — End-to-end execution

Run:

```bash
python3 run_demo.py
```

Highlight the current `SEV2`, `monitoring` status, owner and service, source evidence, `conflicting_severity`, and the approval requirement on restarting workers. Show the four trajectory entries: context, resolution, safety, and verification.

## 2:15–3:10 — Evaluation

Run:

```bash
make evaluate
```

Show `runs/results.json`: baseline 29.9, HandoffGuard 100.0, +70.1 points over 12 identical synthetic cases. Explain the primary score’s three equal components and show `INC-011`, the challenging case with changing status plus a conditional restart.

## 3:10–3:40 — Changelog

Show `IMPROVEMENT_CHANGELOG.md`. Highlight latest-claim resolution, visible conflicts, targeted safety gates, and the verifier. Mention the removed experiment: gating every action created needless approvals for benign monitoring tasks.

## 3:40–4:00 — Insight and limitation

“The hot take is that the most useful agent may be the verifier allowed to say ‘not ready.’ These are in-sample synthetic results; the next step is a frozen workflow and a blinded, human-labeled anonymized dataset.”
