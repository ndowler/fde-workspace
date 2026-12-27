# FDE Workspace

A team of Claude Code agents that takes a request like "we need a dashboard" from raw notes to a measured result. Each stage is a folder, each handoff is a file you can read, and the work stops for a person at five gates.

I'm a forward-deployed engineer: I sit with a team, find the work that eats their week, and build something that gives the time back. This is how I'd run many of those at once without becoming the bottleneck. The example team, people and numbers are all made up.

**[Try Sign or Hold](https://ndowler.github.io/fde-workspace/)** · [Follow the example](#follow-the-example) · [HR AI Lab](https://github.com/ndowler/ndowler/blob/main/HR-AI-Lab.md)

## Would you sign this?

An agent drafted an email to a coordinator and stopped for approval:

> A is free on Thursday 4 February in the afternoon, so let's use that.

It worked from this note:

> B wants to try it once with A next to them before doing it alone. free Thursday 2027-02-04 afternoon

<details>
<summary>Reveal what happened</summary>

The note is about B. Nothing in it says A is free. Another email in the same batch says "[if A is free](engagements/example-leave-desk-digest/6-adopt/outbox/1-lead.md)". Both were approved in the same minute.

The gate worked: the agent stopped and nothing was sent. The review didn't. All nine approvals in [the log](engagements/example-leave-desk-digest/approvals.md) rest on one blanket yes to running the whole example.

</details>

**[Try all three files in your browser](https://ndowler.github.io/fde-workspace/)**. No install, login or API key.

## How it works

```mermaid
flowchart LR
  N[Raw notes] --> D[Intake and discover]
  D --> P[Prioritize]
  P --> G1{Sign the build order?}
  G1 --> S[Design]
  S --> R1[Independent review]
  R1 --> G2{Sign the spec?}
  G2 --> B[Build]
  B --> R2[Independent review]
  R2 --> G3{Go live?}
  G3 --> A[Adopt and operate]
  A --> G4{Send each message?}
  G4 --> M[Measure and harvest]
  M -.->|New rules| N
```

The fifth gate covers anything written for the public.

- **The folder is the state.** An engagement is at the first stage it hasn't handed off. There is no database and no status field to forget.
- **A script checks each handoff, not the agent.** `fde.py` refuses to move on if a file is missing, a heading is gone, a blank is unfilled, a score doesn't add up or an approval is missing.
- **Changing a signed file cancels the signature.** Each approval stores a fingerprint of what was approved.
- **No baseline, no build.** Discovery has to record time, volume and error rate, or there is nothing to measure against later.
- **Agents never send anything.** They put drafts in an outbox. You send them.

Thirteen agents do the work: one for each of the ten stages, plus an orchestrator, a reviewer that only sees finished work, and a librarian that keeps what can be reused.

**What is proven.** 16 tests cover the gates, handoffs and guards. On December 27, 2026 the agents took one made-up engagement through all ten stages, stopping at the first four gates. In that run a reviewer recomputed the spec's sample numbers, and later broke the finished script in eight ways to check that its tests noticed.

**What is not.** No real team has used it. The public gate has only been tested in code. The first four stages ran on a general-purpose agent reading the same instructions, before the named agents were in use. The handoff to my [software factory](https://github.com/ndowler/software-factory) was read correctly by the factory, but I haven't started a paid build from it. The unattended command below is untested.

## Follow the example

A fictional Leave Desk asks for a dashboard. Read these in order:

| File | What to look for |
|---|---|
| [Raw notes](engagements/example-leave-desk-digest/0-intake/notes.md) | The ask is a dashboard. The problem is a three-hour Monday email. |
| [Build order](engagements/example-leave-desk-digest/2-prioritize/build-order.md) | Three candidates scored, and where the score and the hours disagree. |
| [Spec](engagements/example-leave-desk-digest/3-design/SPEC.md) and [its review](engagements/example-leave-desk-digest/3-design/review.md) | A small script that stops instead of guessing. |
| [The script](engagements/example-leave-desk-digest/4-build/leave-desk-digest/digest.py) | Real code with 25 tests. |
| [Runbook](engagements/example-leave-desk-digest/5-deploy/runbook.md) | The check that passes with the wrong file. |
| [Impact](engagements/example-leave-desk-digest/8-measure/impact.md) | From three hours to 20 minutes, and why it hasn't paid for itself yet. |
| [Harvest](engagements/example-leave-desk-digest/9-harvest/harvest.md) | Two lessons that became rules for the next engagement. |

I wrote none of those files by hand. Claude made up the team's notes, and the agents wrote the rest from them. System names were made generic before publishing, so the fingerprint on the spec's approval no longer matches its file.

## Try it

You need Python 3.9 or newer and nothing else. These commands don't call a model:

```sh
git clone https://github.com/ndowler/fde-workspace.git
cd fde-workspace
python test_fde.py
python fde.py new-engagement "Leave Desk"
python fde.py advance leave-desk-first
```

The last one refuses, and says why:

```
stopped: leave-desk-first stays at 0-intake
  fix: brief.md is missing
```

To run the agents, open the folder in [Claude Code](https://claude.com/claude-code):

1. `/new-engagement Payroll Desk`
2. Drop made-up notes into the new `0-intake/` folder, or paste them in chat.
3. `/advance`

You get a brief, a pain map, a baseline and a ranked build order. If something is missing, you get questions instead.

## Run your day

1. Read `portfolio/decisions-needed.md`, or type `/status`.
2. Answer or approve in chat. Each approval brings up a permission prompt, and that prompt is the gate.
3. Type `/advance`. Every engagement moves until it needs you again.

`portfolio/queue.md` ranks what to build next across teams. To start an item, run the command in its row.

| Gate | You read |
|---|---|
| Build order | `2-prioritize/build-order.md` |
| Spec | `3-design/SPEC.md`, after the reviewer passed it |
| Production | `5-deploy/release-notes.md` and `runbook.md` |
| Messages | Each file in `6-adopt/outbox/` or `7-operate/outbox/` |
| Public | Each file in `public/`, with every figure in it listed |

Changed your mind? `python fde.py reopen <engagement> <stage>` goes back a stage and archives the later work. `python fde.py archive <path>` is the only way to remove a file.

### Add a rule

1. Add it to `stages/<stage>/CLAUDE.md`. It applies to every engagement from the next agent run.
2. If an output must always contain something, add a `## Heading` or a frontmatter key to its template instead. The stage can't close without it.
3. Run `python test_fde.py`, then commit.

### Build with the software factory

Run `factory init` once in the product repo. After you approve the spec, the build agent runs `python fde.py factory <engagement> --repo <path>`. That copies the design files over and queues the open items. You review, commit and start `factory run`.

### Run it unattended

Not tested yet. Log the CLI in first with `claude auth login`.

```sh
claude -p --agent orchestrator --permission-mode acceptEdits "advance everything"
```

## Before you use this for real

- **Keep real engagements out of any public copy.** Clone it to your work machine and use a private remote there.
- **A gate is only as good as the reading.** It stops the work and records what you said. It can't tell whether you read the file.
- **The guards catch slips. They aren't a sandbox.** A hook blocks deleting, sending through connectors, data files, secrets and writing outside an agent's folder. A script an agent writes can get around it, and the hook can't recognize a name in prose.
- **Agents see what your accounts can see.** Connect them to HR systems with that in mind.
- **Replace the example values.** That means `policies/sensitivity.md`, `policies/systems.md` and `evidence/success-metrics.md`. Copy `policies/denylist.example.txt` to `policies/denylist.txt` and add your internal names, or public drafts can't be checked.
- **The guard needs `python` on your PATH.** If your command is `python3`, change it in `.claude/settings.json`.

## Layout

| Path | What it holds |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | The rules every agent follows |
| [`stages/`](stages) | One folder per stage: its rules and its templates |
| [`engagements/`](engagements) | One folder per engagement, with the same ten stages inside |
| [`.claude/`](.claude) | The 13 agents, three commands, and the guard's settings |
| [`fde.py`](fde.py), [`test_fde.py`](test_fde.py) | Handoffs, gates and guards in one file, and its tests |
| [`portfolio/`](portfolio) | Status, queue and open decisions, rebuilt by `fde.py status` |
| [`library/`](library), [`evidence/`](evidence), [`public/`](public) | Reusable pieces, results, and drafts for publishing |
| [`DECISIONS.md`](DECISIONS.md) | Why things are the way they are |

## License

MIT

Personal project. No employer code or data. Views are my own.
