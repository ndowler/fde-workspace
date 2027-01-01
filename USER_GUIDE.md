# Your first FDE engagement

[Set up](#set-up-once) · [Try it](#try-it-with-the-leave-desk) · [Follow all ten stages](#follow-all-ten-stages) · [Start your day](#start-your-day) · [Get unstuck](#get-unstuck)

> “We need a dashboard.”

That’s how the fictional Leave Desk team opened its [first call](engagements/example-leave-desk-digest/0-intake/extract.md). One question changed the plan. **What do you need it for?**

![Behind the dashboard request, a coordinator spends three hours counting by hand for one weekly email.](docs/images/monday-digest.png)

Every Monday, a coordinator spent three hours preparing a summary email called a digest. One director read just two numbers. A small script could do the counting, and the coordinator could still check the email before sending it.

One project with a team is called an **engagement**. It gets its own folder. As the Forward Deployed Engineer (FDE), you bring the team’s notes, make decisions and check what changed. Claude Code agents draft the documents, build and test the solution, and flag what they need from you.

**Just exploring?** Jump straight to the [ten stages](#follow-all-ten-stages). Every example there opens a finished file. You can read the whole story without running anything.

## Set up once

1. Open the folder containing [`fde.py`](fde.py) in Claude Code. Open a terminal in that same folder.
2. Run the two commands below in the **terminal**. Look for Python 3.10 or newer and a final `OK`. The workspace uses Python’s standard library.

   ```sh
   python --version
   python test_fde.py
   ```

   If your command is `python3`, use it throughout and update the Python commands in [Claude Code settings](.claude/settings.json) too.
3. Before working with a real team, review the [sensitivity rules](policies/sensitivity.md) against company policy and replace the sample [success metrics](evidence/success-metrics.md) with yours.
4. For public drafts, copy [the denylist example](policies/denylist.example.txt) to `policies/denylist.txt` if it doesn’t exist. Add internal names, hosts and restricted programs, one pattern per line. Git ignores this local file.

> **Keep real work on your work machine.** Use roles in notes and aggregate counts from [approved systems](policies/systems.md). Keep employee records, raw exports and secrets out of files and chat. The automated checks can miss identifying details in ordinary prose.

## Try it with the Leave Desk

Use **Claude Code chat** for commands that start with `/` and the **terminal** for commands that start with `python`.

### 1. Give the team a folder

In chat, enter `/new-engagement Example Leave Desk`. The team name is “Example Leave Desk” and the default short name is `first`. You can also ask in plain English.

> Start an engagement for the team “Example Leave Desk” with the short name “first”.

Look for `engagements/example-leave-desk-first/`. This is your practice copy. The finished example ends in `-digest` and stays separate. Names starting with `example-` appear in status but stay out of the real build queue.

### 2. Bring the conversation

Copy the [fictional call notes](engagements/example-leave-desk-digest/0-intake/extract.md) to `0-intake/extract.md`. This sample already includes the [reviewed extract header](stages/0-intake/templates/extract.md). Put the [follow-up notes](engagements/example-leave-desk-digest/1-discover/notes.md) in `1-discover/notes.md`.

For a real team, keep source material in its approved system. Write only a reviewed, team-level extract in that local file. A few useful details go a long way.

- Who can say yes and make time for the work?
- What does someone actually do on a busy day? Which step do they dread?
- How long does it take, how much work comes through, and how often does something go wrong? Include dates and sources where you have them.

Leave gaps open. The agent can ask a much better question once it knows the rest of the story.

### 3. See what comes back

In chat, enter `/advance example-leave-desk-first`. The orchestrator picks the next agent and keeps going until it needs you. A good first stopping point is a question or a ranked list of ideas to review.

![You run /advance. Claude pauses to ask about the counting rule, and you answer in chat.](docs/images/advance.png)

**If you get a question**, answer in chat. For example, the follow-up notes settle a tricky counting rule.

> Count calendar days from the hold date. Exactly 14 days is fine. Show it separately on day 15.

Claude checks off the question in that stage’s `questions.md` and records your answer. If you step away, use the same `/advance` command to resume.

**If you get a decision**, open the linked file. Ask for a change or name exactly what you approve. For practice, stop before approving and explore the finished example below.

**Done practicing?** To take the practice folder out of daily status, run these commands in the terminal. They move your practice work to `_archive/` and refresh the list. The finished example stays put.

```sh
python fde.py archive engagements/example-leave-desk-first
python fde.py status
```

## Follow all ten stages

### Find the work worth doing

| Stage | What to look for in the fictional example |
| --- | --- |
| **0 · Intake** | The [brief](engagements/example-leave-desk-digest/0-intake/brief.md) separates the dashboard request from the Monday problem. Check the sponsor and the sensitivity of the data involved. |
| **1 · Discover** | The [pain map](engagements/example-leave-desk-digest/1-discover/pain-map.md) shows where the counting rules break down. The [baseline](engagements/example-leave-desk-digest/1-discover/baseline.md) records time, volume and errors before anything changes. |
| **2 · Prioritize** | The [build order](engagements/example-leave-desk-digest/2-prioritize/build-order.md) explains why the digest beats two other ideas. **You approve the ranking.** Every idea waits for a separate [allocation](README.md#allocate-work). The worked example took the build route. |

Each idea gets five scores from 1 to 5. Add pain, frequency, feasibility and reuse, then subtract sensitivity. The digest scored **5 + 4 + 5 + 4 − 5 = 13**. Paperwork reminders probably took more team hours, but directors had spotted errors in the digest and the team already had the tools to fix it.

### Build it and put it to work

| Stage | What to look for |
| --- | --- |
| **3 · Design** | The [spec](engagements/example-leave-desk-digest/3-design/SPEC.md) says what must work. [Decisions](engagements/example-leave-desk-digest/3-design/DECISIONS.md) explain the choices. The [punchlist](engagements/example-leave-desk-digest/3-design/PUNCHLIST.md) breaks the build into testable tasks. After an independent [review](engagements/example-leave-desk-digest/3-design/review.md), **you approve all three files together**. |
| **4 · Build** | Open the [working tool](engagements/example-leave-desk-digest/4-build/leave-desk-digest/README.md) and [build log](engagements/example-leave-desk-digest/4-build/build-log.md). A second [review](engagements/example-leave-desk-digest/4-build/review.md) checks the result against the spec and reruns the tests. |
| **5 · Deploy** | Read the [release notes](engagements/example-leave-desk-digest/5-deploy/release-notes.md) and [runbook](engagements/example-leave-desk-digest/5-deploy/runbook.md). Could someone recover if it broke tomorrow? **You approve both with the reviewed product revision, trigger the release and confirm it’s live.** The agent records [what passed in production](engagements/example-leave-desk-digest/5-deploy/verification.md). |

The example runs locally. For your team, use the current [hosting table](policies/sensitivity.md). Restricted work also needs a security review recorded in the design decisions before building.

### See what sticks

| Stage | What to look for |
| --- | --- |
| **6 · Adopt** | The [training plan](engagements/example-leave-desk-digest/6-adopt/enablement-plan.md) names who will learn the tool. A [first-run playbook](engagements/example-leave-desk-digest/6-adopt/playbooks/first-digest-with-a.md) walks them through it. **You approve and send each [message](engagements/example-leave-desk-digest/6-adopt/outbox/1-lead.md).** |
| **7 · Operate** | The [support log](engagements/example-leave-desk-digest/7-operate/support-log.md) tracks what went wrong. Keep adding support notes here after the stage closes. Bugs get tests, training gaps get clearer instructions, and new requests go back for ranking. **You approve and send replies too.** |
| **8 · Measure** | The [impact report](engagements/example-leave-desk-digest/8-measure/impact.md) revisits the baseline. Check who used the tool, what it cost and which targets remain open. |
| **9 · Harvest** | The [retrospective](engagements/example-leave-desk-digest/9-harvest/harvest.md) suggests improvements for you to accept or decline. The librarian [records what it filed](engagements/example-leave-desk-digest/9-harvest/filed.md) in the [library](library/INDEX.md) and [evidence](evidence/INDEX.md). |

**So, did Mondays get better?**

![Average preparation time fell from three hours to 20 minutes. The team is still checking the counts for accuracy.](docs/images/results.png)

In this fictional example, coordinator A went from three hours on average to 20 minutes. Two of the seven digests still took over half an hour. Nobody had spotted a wrong count yet, but the team wanted eight digests before calling that a win. That last detail belongs in the result too.

## Start your day

Type `/status` in Claude Code or ask “What’s waiting on me across my FDE engagements?” You can also run `python fde.py status` in the terminal and open the files below.

| Your question | Where to look |
| --- | --- |
| What needs my attention? | [Decisions needed](portfolio/decisions-needed.md) lists questions, approvals and messages waiting for you. |
| Where did we leave off? | [Status](portfolio/status.md) shows the current stage and blocker for each engagement. |
| What did this cost? | [Effort](portfolio/effort.md) summarizes logged work and observed outcomes. Keep `effort.md` and `commitments.md` current in each engagement. |
| What could we tackle next? | [Queue](portfolio/queue.md) ranks unstarted ideas from approved build orders across teams. Higher reuse breaks a tie. |

Reply in chat. Claude regenerates these pages and both indexes when it refreshes status, so edits to them disappear.

Use `/advance` to move **all** engagements forward, or add a folder name to focus on one.

**Ready for the next idea?** Copy the command from its queue row into your terminal. Replace `<short-name>` with a fresh name like `faq`. A follow-on engagement starts fresh with a reference to the ranked candidate. A `start` command instead allocates the measured candidate. Choose a [route](README.md#allocate-work) and quote your decision. Run `/advance` with its new name.

### What your approval does

When you’re ready, be specific in chat. For example, “I approve the Leave Desk build order as written.” Check the item in the Claude Code permission prompt before allowing it. Claude records your words and a fingerprint of the files in [an approval log](engagements/example-leave-desk-digest/approvals.md). If the content changes, the old approval no longer covers it.

For an outgoing message, check the recipient, channel, wording and every declared attachment in `outbox/`. **You send it yourself.** If you decide against sending it, [archive the draft](#go-back-safely).

### When you want a public story

Ask the librarian to turn a specific [evidence entry](evidence/INDEX.md) into a draft. It removes identifying details and restricted material. Run `python fde.py scan public/story.md` with your draft’s filename. Resolve every `BLOCK` and review each `FIGURE`. A clean scan can still miss clues that identify a team.

The reviewer checks the claims and privacy risks in `public/reviews/`. After a passing review, check the draft and every figure yourself before approving. Files in [`public/`](public/) are drafts. Publishing is a separate step you take in your personal repo.

## Get unstuck

Start with `python fde.py check example-leave-desk-first` in the terminal. Substitute your own engagement folder name.

| What you see | What to do |
| --- | --- |
| `not started` in status | For intake, provide the reviewed `0-intake/extract.md`. Then run `/advance` with the engagement name. |
| `Nick:` | This is your turn. Answer the open question or review the linked item in chat. |
| `fix:` | Let `/advance` send the problem to the stage agent. If the same issue survives two attempts, inspect the named file alongside its [template](stages/). |
| An outdated review or `verdict: fix` | Run `/advance` so the agent can address the findings and the reviewer can check the latest version. |
| `ready to advance` | Use `/advance` in chat to continue. The terminal command `python fde.py advance <engagement>` only closes one ready stage. If the first line says `the end`, you’re finished. |
| An empty queue | Check whether the ranking stage has closed and there are unstarted ideas. The fictional example is excluded. |

### Go back safely

All ten stage folders exist from day one. When a stage closes, the workspace copies only the declared outputs to `context/`. The allocation in `selection.md` determines which stages apply. Nested folders like `outbox/` and `playbooks/` stay in the original stage.

**If you change your mind**, reopen the earliest affected stage. For example, if the scope changes during the build, reopen design using your engagement’s name.

```sh
python fde.py reopen example-leave-desk-first 3-design
```

This keeps the design files for editing and moves the design handoff, later handoffs and **all later stage work** into a dated `_archive/` folder. Make the change in `3-design/`, leave `context/` alone and resume with `/advance example-leave-desk-first`.

To retire just one file, use `python fde.py archive <path>` with its actual path. The command prints where it moved the file.

## Optional tools

**Build in a product repo.** If you use the software factory, run `factory init` once in the product repo. After design closes, the build agent runs the following command from this workspace. Replace the example name and path with yours.

```sh
python fde.py factory example-leave-desk-first --repo "../digest-app"
```

It copies the three design files and queues open tasks, skipping IDs already queued. Review and commit the files, then start the printed `factory run` command yourself. Runs cost money. Once `7-operate/PUNCHLIST.md` exists, the same command queues fixes only. Without the factory, the build agent can work through the tasks directly.

**Run unattended.** The [README](README.md#run-it-unattended) includes an untested command for the orchestrator. It stops for decisions and leaves approvals to your interactive session. Nothing runs on a schedule by default.

**Improve the workflow.** Put a lesson in the relevant [stage rules](stages/), or add a required heading or field to that stage’s template. Template checks also apply to work in progress. Run `python test_fde.py` after changes. See [the agent rules](CLAUDE.md) for who does what and [the decision history](DECISIONS.md) for why.

[Back to the top](#your-first-fde-engagement) · [Quick reference](README.md) · [Decisions waiting for you](portfolio/decisions-needed.md)
