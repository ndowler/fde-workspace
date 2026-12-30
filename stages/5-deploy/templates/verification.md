---
release: {{python fde.py digest <engagement> 5 after checking the deployed revision and target}}
verdict: {{pass | fix}}
checked_on: {{YYYY-MM-DD}}
---
# Verification: {{name}}

## Live checks
| Acceptance criterion | Result | Evidence |
|---|---|---|
| {{...}} | {{...}} | {{...}} |

## Rollback test
{{Result, or "Not tested" and why}}
