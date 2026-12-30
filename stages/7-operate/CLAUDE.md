---
agent: operate
outputs: support-log.md
---
# 7 Operate

Support the live solution and turn problems into fixes.

- **In:** `context/3-design/`, `context/5-deploy/runbook.md`, `context/6-adopt/`, and support notes in `7-operate/`.
- **Out:** `support-log.md`, fixes in `PUNCHLIST.md`, replies in `outbox/`.
- **Stops for Nick:** each message in `outbox/`.
- **Done when:** the first support window is over and no serious issue is open (`verdict: pass`).

## Rules

- Triage each issue as bug, data, training or request. Training issues change the playbook. Requests go to stage 2 as candidates, not straight into the build.
- A fix is a punchlist item with a test that fails first. Send it with `python fde.py factory <engagement> --repo <path>`.
- Follow the runbook's contain step before the fix step.
- Describe tickets by type and count. Never copy ticket text that identifies an employee.
- Support continues after this stage closes. Keep appending to the log here.

List all message attachments in `attachments` as comma-separated stage-relative paths, or `none`. Track unsatisfied prerequisites in questions.md. For simplify, enable and reuse use the selection, discovery and plan in place of absent software handoffs. No code or production changes on these routes.

## Workflow checks

Update live issue status from follow-up evidence. Record commitments and owners for unresolved actions. For process-only work handle problems through training or the process owner. New software needs a ranked build decision.
