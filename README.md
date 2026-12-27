# FDE Workspace

Agents carry each engagement from the first conversation to a measured result. You make the decisions.
The rules agents follow are in `CLAUDE.md`. Why things are the way they are is in `DECISIONS.md`.

Open Claude Code in this folder. Plain words work too: "advance the leave desk" does the same as the command.

## Start a day

1. Read `portfolio/decisions-needed.md`, or type `/status`.
2. Answer or approve in chat. An approval brings up a permission prompt; that prompt is the gate.
3. Type `/advance`. Every engagement moves until it needs you again.

`portfolio/queue.md` shows what to build next across teams. `portfolio/status.md` shows where everything is.

## Start an engagement

1. `/new-engagement Leave Desk`
2. Drop raw notes or a transcript into the new `0-intake/` folder, or paste them in chat.
3. `/advance`. You get a brief, a pain map, a baseline and a ranked build order, plus questions if something is missing.

To build the next item from a team's ranking, run the command in its `portfolio/queue.md` row. It starts at design.

## Where it stops for you

| Gate | You look at |
|---|---|
| Build order | `2-prioritize/build-order.md` |
| Spec | `3-design/SPEC.md`, after the reviewer passed it |
| Production | `5-deploy/release-notes.md` and `runbook.md` |
| Messages | each file in `6-adopt/outbox/` or `7-operate/outbox/`. You send them |
| Public | each file in `public/`, with every figure in it listed |

Editing an approved file cancels its approval. Agents can also stop on an open question in a stage's `questions.md`.

## Change your mind

- `python fde.py reopen <engagement> <stage>` goes back a stage and archives the later work.
- `python fde.py archive <path>` is the only way to remove a file. It moves to `_archive/`.

## Add a stage rule

1. Add the rule to `stages/<stage>/CLAUDE.md`. It applies to every engagement from the next agent run.
2. If an output must always contain something, add a `## Heading` or a frontmatter key to its template instead. A stage can't close without it, including one already in progress.
3. Run `python test_fde.py`, then commit.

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

It works until each engagement needs you. Log the CLI in first (`claude auth login`). This exact command has not been tested yet; the orchestrator agent itself has, from the desktop app. Nothing is scheduled.

## Set up on a new machine

1. Python 3.9 or newer, available as `python`, and Claude Code. If the command is `python3`, change it in `.claude/settings.json`.
2. Copy `policies/denylist.example.txt` to `policies/denylist.txt` and add internal names, hosts and restricted programs. It is git-ignored. Public drafts can't be checked without it.
3. Run `python test_fde.py`.
4. Replace the placeholder metrics in `evidence/success-metrics.md` with yours.

Never put a real engagement in a public copy. Clone this to your work machine and use a private remote there.

## What the guards can't do

A hook blocks deleting, sending through connectors, data files, secrets and edits outside an agent's folder. It catches slips. It isn't a sandbox: a script an agent writes and runs can get around it, and it can't recognize a name in prose. Data access is limited only by the permissions of the accounts you connect.

## Worked example

`engagements/example-leave-desk-digest/` is a made-up team taken through all ten stages. Every person, number and quote in it is fictional. System names in it were made generic before publishing, so the fingerprint of its spec approval no longer matches the file.
