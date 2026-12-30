---
restricted_policy_reference: pending
---
# Sensitivity levels

The hosting matrix is provisional. Before real restricted work, have the responsible policy owner review the matrix and replace pending with the approval reference and date. Each restricted design also needs a project-specific security review. Fictional exercises do not establish company approval.

Intake sets the level. Every later stage obeys it, and `fde.py` refuses a spec whose `hosting` isn't listed for its level.

| Level | Example | Hosting | Tools |
|---|---|---|---|
| public | published policy, job postings | local, hub, low-code, ticketing | any approved tool |
| internal | process docs, aggregate counts | local, hub, low-code, ticketing | any approved tool |
| confidential | names, tickets, org data | local, low-code, ticketing, warehouse | only tools that act with the asking user's own access |
| restricted | pay, performance, health, immigration, investigations | local, ticketing, warehouse | same as confidential, and a security review recorded in `DECISIONS.md` before build |

`local` means it runs on the machine of someone who already has the data, sends nothing anywhere, and writes no
record-level data to disk. Anything less strict isn't `local`.

These are example values. Replace them with what your own security team allows.
