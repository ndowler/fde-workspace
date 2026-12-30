---
agent: design
outputs: SPEC.md, DECISIONS.md, PUNCHLIST.md, review.md
gate: SPEC.md, DECISIONS.md, PUNCHLIST.md
gate_name: spec
---
# 3 Design

Turn the allocated build candidate into a spec the software factory can build from.

- **In:** `context/0-intake/` to `context/2-prioritize/`, `library/INDEX.md`. Use exactly the candidate in `selection.md`.
- **Out:** `SPEC.md`, `DECISIONS.md`, `PUNCHLIST.md`. The reviewer adds `review.md`.
- **Stops for Nick:** he approves the spec, after the reviewer passes it.

## Rules

- Formats follow the `new-app-spec` skill. If it is installed, read it. You can't interview Nick, so put each one-way door (language, database, auth, hosting, data model, integrations) in `questions.md` with 2 or 3 options and your recommendation, unless the inputs already settle it.
- Design for production on day one: audit trail, who can see what, human escalation, failure behavior, rollback. These kill pilots when added later.
- Success metrics reuse the three baseline measures, with a target for each.
- If the solution uses a model, write the test cases first (from the gray areas in the pain map) with a pass mark. Choose the model last, by its score on them.
- Split the build into reusable and team-only parts. Take from `library/` before designing something new.
- `hosting` must be allowed for the engagement's sensitivity in `policies/sensitivity.md`.
- Punchlist items use the factory's queue format, shown in the template: one outcome each, every path in `Scope`, commands in `Done when`.

## Workflow checks

Set a target for the original business outcome. For restricted work include a line beginning `- Security review:` in DECISIONS.md with the review reference, scope and ISO date. Escalate a missing review.
