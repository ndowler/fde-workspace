---
team_contact: Coordinator A
date: 2027-01-25
---
# Enablement plan: Leave Desk Monday digest

Fictional example. The company, team and numbers are made up to test this workspace. The date above is the date of the latest evidence used.

## What goes away
Coordinator A: "I dread Mondays. I'm in at 7 just to do the digest and then I'm behind on real cases till Wednesday".

| Goes away | Stays |
|---|---|
| Sorting, counting and grouping about 60 cases by hand. The whole digest took A about 3 hours | Exporting the cases and deleting the export afterwards |
| Opening every on-hold case to find its date, about 40 minutes of that | Fixing missing or mistyped dates in the case system |
| Having to know A's unwritten on-hold rule when covering | Reading the digest before it goes out, then pasting and sending it by 10am |

The target is under 30 minutes a Monday. Nobody has timed it yet, so the messages don't promise it.

## Who needs what
| Group | What they need to do differently | How they learn it | By when |
|---|---|---|---|
| Coordinator A | Send the script's digest instead of the hand count. Answer questions from B and the lead. Write down the start and finish time each Monday | Already knows how: ran it on 2027-01-18 and 2027-01-25. The message covers the rest | Monday 2027-02-01 |
| Coordinator B | Make the digest with the script when covering | One try with A alongside, using `playbooks/first-digest-with-a.md` | Thursday 2027-02-04, afternoon |
| Team lead | Tell the directors what changed. Count use each Monday. Make the digest by hand if A and B are both out | The message, and the README on the team drive | Directors told by Friday 2027-01-29. Counting starts 2027-02-01 |
| Three HR directors | Nothing new to do. Know that the counts come from fixed rules, and that the missing due dates line is new | A short email from the lead | Before the 2027-02-01 digest |
| The other three coordinators | Nothing. They don't make the digest and don't want training | No message, no session | Not needed |

- **Until B has had the session, B doesn't make the digest with the script alone.** If A is out on 2027-02-01, B counts by hand, starting at 6am. B has done that once from the README.
- **A still has to confirm the Thursday.** B is free that afternoon. Nobody has said whether A is.
- **No hands-on training program or SCALES.** One person needs one practice run, and nobody has asked to build their own tool.

## Messages
Nick approves each one. Nothing has been sent.

| File in `outbox/` | To | Sent by | When |
|---|---|---|---|
| `1-lead.md` | Team lead | Nick | As soon as it is approved, by Wednesday 2027-01-27 |
| `2-coordinator-a.md` | Coordinator A | Nick | Same day |
| `3-coordinator-b.md` | Coordinator B | Nick, with the playbook attached | Same day, once A has confirmed the Thursday |
| `4-directors.md` | Three HR directors | The lead. Nick passes on the approved text with message 1 | By Friday 2027-01-29 |

## How we count use
- **The number:** February Mondays when the digest sent to directors was made with the script, out of 4 (1, 8, 15 and 22 February 2027).
- **Where it comes from:** the email the lead already gets. A script digest ends with `Counted by digest.py` and a version number. A hand count leaves that line out.
- **Who counts:** the lead writes yes or no each Monday, who made it, and the reason for any no.
- **What counts as adopted:** 4 out of 4, which is the lead's own definition of success. A hand count is a no, even if the script stopped for a good reason.
- **Also needed for B's cover:** B has made one digest with the script. A tells the lead after the session.

A's start and finish times don't count use. They are for the measure stage: nobody logged times on the two side-by-side Mondays, so the time saved can't be shown without them.

## If people don't use it
The lead asks Nick for help after the first no that isn't explained by a bad case date.

| What we see | What we'd check | What we'd change |
|---|---|---|
| A sends a hand count | Did the script stop, or does A not trust a number? | Bad date: fix the case and export again. Doubt: A and the lead compare that one line with the hand count |
| A uses the script but Monday is still long | Is A still opening on-hold cases out of habit? | Remind A that the hold date column held up: A checked 12 and all matched |
| B counts by hand when covering | Did the Thursday session happen? Where did B get stuck? | Do the session again on a real Monday with A there, and fix the README line that failed |
| The script keeps stopping | Is it the same field each time? | One case: fix it in the case system. Every case: the export changed, so the lead asks Nick |
| A director questions a number | Which line, and which rule? | The lead answers from the README. If the number is wrong, stop using the script until the cause is known |
