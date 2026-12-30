---
agent: measure
outputs: impact.md
---
# 8 Measure

Compare today with the stage 1 baseline.

- **In:** `context/1-discover/baseline.md`, `context/3-design/SPEC.md`, `context/6-adopt/`, `context/7-operate/`, and measurements in `8-measure/`.
- **Out:** `impact.md`.
- **Done when:** time spent, volume and error rate each have a before, an after, a source and a verdict against the spec's target.

## Rules

- Measure the same way the baseline was measured. If you can't, say what changed.
- Report misses as plainly as wins. "Used by 3 of 8 people" is a finding.
- Say what else could explain the change.
- Include the cost: build time, running cost and support time.
- Show the arithmetic for any total or yearly figure, and label projections as projections.

## Workflow checks

On non-build routes use adoption targets. Copy `outcome` from the baseline and evaluate the actual change. Separate gross observed savings from estimated incremental benefit. Use numeric hours or unmeasured. Team ownership means the team can maintain the change without Nick. Record interim work in commitments.md and set `follow_up` to the exact action or `none` if final.
