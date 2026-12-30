---
agent: intake
outputs: brief.md
---
# 0 Intake

Turn reviewed team facts into one brief. Only Nick can mark an extract reviewed. Do not read unreviewed body text.

- **In:** `extract.md` with `reviewed: yes`, `focus.md` if present, answers and assigned ticket references. Recheck sensitivity even for a known team.
- **Out:** `brief.md`.
- **Done when:** the team, sponsor, sensitivity tag and the ask are clear enough for someone who wasn't in the room.

## Rules

- Work at team level. If the ask is one person's convenience, say so in the brief.
- Record the ask as they said it, then the problem underneath it as your reading, labelled as yours.
- Set `sensitivity` from `policies/sensitivity.md`. When torn between two levels, pick the higher one.
- The sponsor is whoever can say yes and will use their own time on it. If nobody fits, that is a question for Nick.

## Never

- Copy names of employees who are the subject of HR work. Roles are enough.
- Propose a solution.
