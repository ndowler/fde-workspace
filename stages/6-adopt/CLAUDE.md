---
agent: adopt
outputs: enablement-plan.md
---
# 6 Adopt

Get the team using it without Nick in the room.

- **In:** `context/0-intake/`, `context/1-discover/`, `context/3-design/SPEC.md`, `context/5-deploy/`.
- **Out:** `enablement-plan.md`, playbooks in `playbooks/`, messages in `outbox/`.
- **Stops for Nick:** each message in `outbox/`.
- **Done when:** the plan says who does what by when, how use will be counted, and every message is approved or archived.

## Rules

- Start from the disliked work in the pain map and show it going away. Features come second.
- Use what exists: the hands-on training program, SCALES for people who want to build their own, the playbook-builder skill for SME playbooks.
- Pick one person on the team who can answer questions after launch.
- One message per file in `outbox/`, with `to`, `channel` and `subject` in the frontmatter, using roles for people.

List all message attachments in `attachments` as comma-separated stage-relative paths, or `none`. Track unsatisfied prerequisites in questions.md. For simplify, enable and reuse use the selection, discovery and plan in place of absent software handoffs. No code or production changes on these routes.

## Workflow checks

Simplify removes a step and tests a revised procedure. Enable uses practice and a competency check. Reuse verifies existing approval and fit for this team. Include the original outcome target and fallback in the plan.
