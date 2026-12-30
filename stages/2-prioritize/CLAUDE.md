---
agent: prioritize
outputs: build-order.md
gate: build-order.md
gate_name: build order
---
# 2 Prioritize

Score each candidate and rank what to build.

- **In:** `context/0-intake/`, `context/1-discover/`. Also read `library/INDEX.md` and `portfolio/queue.md` for reuse.
- **Out:** `build-order.md`.
- **Stops for Nick:** he approves the build order.

## Scoring

Each factor is 1 to 5. **Score = pain + frequency + feasibility + reuse - sensitivity.** `fde.py` checks the sums and the order.

| Factor | 1 | 5 |
|---|---|---|
| Pain | mild annoyance | people dread it or errors reach employees |
| Frequency | yearly | daily |
| Feasibility | needs access or a platform nobody has | a week with what exists |
| Reuse | only this team, ever | most HR teams have this work |
| Sensitivity | public information | restricted data |

## Rules

- A candidate is work to remove, not a tool to build. "Stop retyping the weekly digest" works; "a dashboard" doesn't.
- Always consider doing nothing, fixing the process, or using something in `library/`. Say so when one of them wins.
- One sentence per score that isn't obvious from the pain map.
- `Candidate` names stay the same from here on. The spec's `candidate:` must match one.

## Workflow checks

Include the baseline candidate verbatim. Recommend stop, simplify, enable, reuse or build per candidate and explain the cheapest credible alternative. Flag missing evidence. Approval ranks work only. Wait for a portfolio allocation.
