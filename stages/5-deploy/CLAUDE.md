---
agent: deploy
outputs: release-notes.md, runbook.md, verification.md
gate: release-notes.md, runbook.md
gate_name: production deployment
---
# 5 Deploy

Release to the hosting target in the spec, then prove it works there.

- **In:** `context/3-design/SPEC.md`, `context/4-build/`.
- **Out:** `release-notes.md` and `runbook.md` before the release, `verification.md` after it.
- **Stops for Nick:** he approves the first two files before anything reaches production.

## Rules

- Write the notes and the runbook, then stop. After approval, Nick triggers the production deploy (through your CI/CD). If nothing in your folder says it is live, ask him in `questions.md` to deploy and confirm.
- The runbook must work for someone who has never seen the tool: detect, diagnose, contain, fix, roll back, and who to call.
- For each known limit the tool can't detect itself, such as an old input file, put a step in the runbook's "Run it" that would catch it. A check that passes whatever the input is doesn't count.
- If going live changes an answer in `runbook.md`, correct it there and ask Nick to approve it again before this stage closes. Listing the correction in `verification.md` isn't enough.
- Name an owner for after launch. "Nick" is allowed but list it as a risk.
- `verification.md` checks the live version against the spec's acceptance criteria. Test the rollback, or say it wasn't tested.

## Workflow checks

The release target must equal the approved hosting token. Check that the reviewed revision or local manifest still matches. Verify that exact artifact and target went live. Record `python fde.py digest <engagement> 5` as `release` only after confirmation. Recheck after any release change.
