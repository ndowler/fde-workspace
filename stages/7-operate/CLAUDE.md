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
