# FDE Workspace

**New here?** [Walk through your first engagement](USER_GUIDE.md) with the fictional Leave Desk team, from “we need a dashboard” to a faster Monday morning.

Agents carry each engagement from the first conversation to a measured result. You make the decisions.
The rules agents follow are in `CLAUDE.md`. Why things are the way they are is in `DECISIONS.md`.

Open Claude Code in this folder. Plain words work too: "advance the leave desk" does the same as the command.

## Start a day

1. Read `portfolio/decisions-needed.md`, or type `/status`.
2. Answer or approve in chat. An approval brings up a permission prompt; that prompt is the gate.
3. Type `/advance`. Every engagement moves until it needs you again.

[Queue](portfolio/queue.md) compares all unallocated candidates, including every team's first choice. [Status](portfolio/status.md) shows the current stage. [Effort](portfolio/effort.md) tracks your time and the measured return.

## Use the page instead

```sh
python gui.py
```

Run it in your own terminal. It opens your browser on a page that shows what is waiting, the full text of what you're deciding on, and a button for the decision. From there you can answer questions, approve, request changes, allocate, advance a stage, write the extract, close follow-ups, log effort and run the agents on one engagement. It also shows past decisions, impact and a weekly summary to copy. Press Ctrl+C in the terminal to quit, which also stops a run.

The page works on the same files through `fde.py`, so Claude Code and the commands below keep working. It never sends a message, deploys, reopens or archives. The one thing it sends out is a ticket comment, when you press "Approve and post".

- **Request changes** adds an item to `changes.md` in the stage folder. Nothing it blocks can be approved until the stage agent ticks it.
- **Run agents** runs the command under [Run it unattended](#run-it-unattended). Log in first with `claude auth login`, and open Claude Code in this folder once to trust it. Without that, Claude Code ignores this workspace's allowed commands.
- **Known limit:** in Claude Code, `approve` and `start` raise a permission prompt. In the page, your click replaces that prompt. A hook refuses agent commands that run `gui.py`, but like the other guards it catches slips and isn't a sandbox. The page listens on this machine only and locks to the browser tab it opened, yet a program running as you could still read or change the files directly.
- After restarting `gui.py`, use the new tab. Old tabs no longer work.

## Start an engagement

1. `/new-engagement Leave Desk`
2. Keep original notes, transcripts and exports in the approved source system. Put a human-reviewed team summary in `0-intake/extract.md` using the [extract format](stages/0-intake/templates/extract.md). Use roles and aggregates. Never paste raw material into chat. The extract stays local and out of Git.
3. `/advance`. You get a brief, a pain map, a baseline and a ranked build order, plus questions if something is missing.

## Allocate work

Approving a ranking leaves the engagement `queued`. No team automatically gets a delivery slot. Choose a row in `portfolio/queue.md`. For a candidate with a matching baseline, record the exact decision, for example

```sh
python fde.py start leave-desk-first --candidate "Monday digest" --route simplify --said "Try written rules first"
```

| Route | Next work |
|---|---|
| `stop` | Close with the reason in `selection.md` |
| `simplify` | Change a process, starting with adoption |
| `enable` | Train the team, starting with adoption |
| `reuse` | Adopt an existing approved solution as-is |
| `build` | Design, review, build, release and adopt |

All active routes include support, measurement and harvest. Use `build` for code or production changes. For a different candidate, run the queue's `new-engagement --after` command with a fresh short name. It carries a reference only. Confirm sensitivity again and collect a candidate-specific baseline. Reopen stage 2 to reconsider an allocation.

[Capacity](policies/capacity.md) defaults to one discovery and one delivery through adoption. Completed work frees its slot. A concurrent transition may ask you to retry. After a crash, check that no command is running before removing a leftover empty `.fde-transition` directory.

## Keep the daily list honest

Record ongoing actions in the engagement's `commitments.md`. Include an owner and date or trigger. Leave Evidence blank until there is proof. The daily list shows all unresolved actions, open support rows and questions even after harvest. Resolve the live records in place. Preserve historical handoffs. A blocked public review appears separately while other decisions still refresh.

Log time from actual observations in `effort.md`. Enter whole minutes, interventions including approvals, and calendar days waiting for a decision. Count each day of waiting once. Approval rows are reported separately. Record gross hours returned and whether the team can maintain the change without you in `impact.md`. Use `unmeasured` when unknown. The portfolio divides reported hours returned by logged Nick hours. It excludes examples and reports the ownership denominator.

Measure the original business outcome alongside time, volume and errors. Compare with the cheapest process change, include work moved outside the timer and link every interim result to a commitment.

## Where it stops for you

| Gate | You look at |
|---|---|
| Build order | `2-prioritize/build-order.md` |
| Allocation | Team, candidate, route and reason in `start` |
| Spec | `3-design/SPEC.md`, after the reviewer passed it |
| Production | `5-deploy/release-notes.md` and `runbook.md` |
| Messages | each file in `6-adopt/outbox/` or `7-operate/outbox/`. You send them |
| Public | each file in `public/`, with every figure in it listed |

For a local build, keep the entire deliverable in one subfolder of `4-build/`. Set `repo` to that folder and `commit` to `in this folder`. For an external Git product, use its absolute checkout path and full clean commit. The reviewer runs the verify command, then `python fde.py digest <engagement> 4`. The release target must equal the approved hosting value. Production approval covers the reviewed revision, release notes and runbook. Check the live revision against that artifact, then record `python fde.py digest <engagement> 5` in verification. Deployment and confirmation remain manual.

List all message attachments in `attachments` as comma-separated paths relative to that stage, or `none`. Review recipients, wording and each attachment before approval. A changed file or missing attachment requires attention. Editing an approved file cancels its approval. Agents can also stop on an open question in a stage's `questions.md`.

## Change your mind

- `python fde.py reopen <engagement> <stage>` goes back a stage and archives the later work.
- `python fde.py archive <path>` is the only way to remove a file. It moves to `_archive/`.

## Add a stage rule

1. Add the rule to `stages/<stage>/CLAUDE.md`. It applies to every engagement from the next agent run.
2. If an output must always contain something, add a `## Heading` or a frontmatter key to its template instead. A stage can't close without it, including one already in progress.
3. Run `python -B -m unittest test_fde test_scenarios test_gui`, then commit.

At the end of an engagement, `9-harvest/harvest.md` proposes rule changes. Add the ones you agree with.

## Build with the software factory

Run `factory init` once in the product repo. After you approve the spec, the build agent runs:

```
python fde.py factory <engagement> --repo <path of the product repo>
```

That copies the spec, decisions and punchlist into the repo and adds the open items to the factory's queue. You review, commit and start `factory run`. After launch, fixes go the same way from `7-operate/PUNCHLIST.md`.

## Run it unattended

```
claude -p --agent orchestrator --permission-mode acceptEdits "advance everything"
```

It works until each engagement needs you. Log the CLI in first (`claude auth login`). Tested on a temporary copy of the example: the agents made one requested change in 53 seconds and altered nothing else but the portfolio status. A new folder must be trusted first: open Claude Code there once and accept the prompt, or the agents stop at their first command. The orchestrator agent itself has worked from the desktop app. Nothing is scheduled.

## Set up on a new machine

1. Python 3.10 or newer, available as `python`, and Claude Code. If the command is `python3`, change it in `.claude/settings.json`.
2. Copy `policies/denylist.example.txt` to `policies/denylist.txt` and add internal names, hosts and restricted programs. It is git-ignored. Public drafts can't be checked without it.
3. Run `python -B -m unittest test_fde test_scenarios test_gui`. The stress tests use temporary folders and a local Git checkout.
4. Before real restricted intake, confirm the hosting matrix with its owner and record the reference and date in `policies/sensitivity.md`. Each restricted design still needs a dated security review.
5. Replace the placeholder metrics in `evidence/success-metrics.md` with yours.

Never put a real engagement in a public copy. Clone this to your work machine and use a private remote there.

## What the guards can't do

A hook blocks deleting, sending through connectors, data files, secrets and edits outside an agent's folder. It catches slips. It isn't a sandbox: a script an agent writes and runs can get around it, and it can't recognize a name in prose. Data access is limited only by the permissions of the accounts you connect.

## Worked example

`engagements/example-leave-desk-digest/` is a made-up team taken through all ten stages. Every person, number and quote in it is fictional. System names in it were made generic before publishing, so the fingerprint of its spec approval no longer matches the file.

The fictional extract is the only example tracked in Git. The example's older handoff notes are preserved in its archive. New handoffs copy declared outputs only. Simulation entries in the example's approval log exercise artifact binding and authorize no real action.
