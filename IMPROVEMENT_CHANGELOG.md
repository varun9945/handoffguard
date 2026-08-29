# Improvement Changelog

| Stage | What changed and why | Evidence | Decision / learning |
|---|---|---|---|
| Baseline | Used the first severity/status keyword, simple owner/service patterns, and raw TODO-like sentences. This represents a reasonable one-pass parser. | 29.9 primary; 89.6% fields; 0% conflict recall; 0% approval recall. | Kept as the fair comparison. First-match extraction is brittle when incident state changes. |
| Iteration 1 | Retained every candidate claim with its source position, then selected the latest explicit value. | Field accuracy rose to 100%; changing status/severity cases resolved correctly. | Kept. Temporal ordering was the main field-accuracy contribution. |
| Iteration 2 | Added conflict warnings whenever distinct claims exist for the same field. | Conflict recall rose from 0% to 100% across five conflict-bearing cases. | Kept. Selecting the latest claim should not erase operational history. |
| Iteration 3 | Added a safety specialist that gates restart, rollback, disable, credential rotation, and failover actions. | Approval recall rose from 0% to 100% across five consequential cases. | Kept. This is the largest safety contribution. |
| Iteration 4 | Added a verifier that checks missing severity, owner, and service and controls `ready_for_handoff`. | `INC-012` remains accurate while explicitly not ready due to missing owner/service. | Kept. Abstention is preferable to invented context. |
| Removed experiment | Initially considered treating every action sentence as approval-required. | This would incorrectly gate benign monitoring and evidence collection in seven cases. | Removed. Approval should follow consequence, not merely imperative wording. |
| Final | Combined ordered evidence, visible conflicts, targeted safety gates, and readiness verification. | 100.0 primary on 12 synthetic in-sample cases, +70.1 points over baseline. | Main contribution: explicit verification and safety boundaries, not more fluent summarization. |

## Limitation

The cases were authored alongside the deterministic workflow, so the result is an implementation benchmark rather than an unbiased estimate of real-world quality. A follow-up experiment should freeze the workflow, collect anonymized handoffs, and have two experienced responders independently label them before evaluation.
