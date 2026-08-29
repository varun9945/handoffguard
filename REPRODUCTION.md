# Reproduction guide

## Clean environment

- OS: macOS, Linux, or Windows with a shell
- Python: 3.9 or newer (verified on Python 3.9.6)
- Dependencies: Python standard library only
- Data: included synthetic `data/cases.jsonl`
- Credentials/network: none
- Approximate runtime: under one second for 12 cases on a laptop
- Approximate cost: $0

From the project root, run:

```bash
python3 --version
python3 -m unittest discover -v
python3 -m src.baseline --input data/cases.jsonl --output runs/baseline.jsonl
python3 -m src.workflow --input data/cases.jsonl --output runs/agent.jsonl --traces
python3 -m src.evaluate --cases data/cases.jsonl --baseline runs/baseline.jsonl --agent runs/agent.jsonl --output runs/results.json
```

Expected test result: 3 tests pass.

Expected evaluation headline:

```text
baseline primary_score: 29.9
agent primary_score: 100.0
change_points: 70.1
```

`runs/baseline.jsonl` contains baseline outputs. `runs/agent.jsonl` contains final outputs and representative trajectories for all four agents. `runs/results.json` contains all aggregate and case-level scores.

Run a realistic example:

```bash
python3 run_demo.py
```

Expected behavior: the current severity is `SEV2`, the earlier `SEV1` produces a conflict warning, status is `monitoring`, and the worker restart requires human approval.

## Evaluation contract

Do not tune one system on different cases from the other. Both predictions must be generated from the same `data/cases.jsonl`. The evaluator compares four current fields, expected conflict labels, and approval requirements. Each aggregate component is weighted equally in the primary score.
