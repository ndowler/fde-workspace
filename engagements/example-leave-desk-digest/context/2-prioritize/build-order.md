---
team: Leave Desk
date: 2027-01-12
---
# Build order: Leave Desk

Fictional example. The company, team and numbers are made up to test this workspace. The date above is the date of the latest evidence used.

Score = pain + frequency + feasibility + reuse - sensitivity, each 1 to 5.

## Ranking
| Rank | Candidate | Pain | Frequency | Feasibility | Reuse | Sensitivity | Score |
|---|---|---|---|---|---|---|---|
| 1 | Stop building the Monday digest by hand | 5 | 4 | 5 | 4 | 5 | 13 |
| 2 | Stop rebuilding the policy FAQ from scratch | 2 | 2 | 3 | 3 | 2 | 8 |
| 3 | Stop copying and pasting paperwork reminders | 2 | 5 | 2 | 3 | 5 | 7 |

## Why this order
**1. Stop building the Monday digest by hand**
- **Pain 5:** coordinator A dreads it, and 3 of the last 8 digests reached directors with a wrong count.
- **Frequency 4:** weekly.
- **Feasibility 5:** my estimate is a week or less. The lead wants a Python script on the laptop that reads the JSON export and prints text to paste. Python is already there and no API login is needed.
- **Reuse 4:** the benefits and onboarding leads both confirmed they send a Monday count email. It isn't a 5 because that is three desks, not most HR teams, and onboarding has no hold status.
- **Sensitivity 5:** the export ties names to leave type, and it can't drop those columns. The digest itself holds only counts and case numbers.

**2. Stop rebuilding the policy FAQ from scratch**
- **Pain 2:** annoying, but nobody dreads it.
- **Frequency 2:** twice a year.
- **Feasibility 3:** a guess. Nobody has described how the rebuild is done or who does it.
- **Reuse 3:** a guess. No other team has been asked.
- **Sensitivity 2:** assumes it uses only policy text and no case data. Not confirmed.

**3. Stop copying and pasting paperwork reminders**
- **Pain 2:** B calls it "the job, whatever", and nobody has asked for help with it.
- **Frequency 5:** daily, all 5 coordinators.
- **Feasibility 2:** the templates are already in the case system, so what's left to remove is the sending. That needs access to the case system, and IT said not this year.
- **Reuse 3:** a guess. No other team has been asked.
- **Sensitivity 5:** each reminder ties a named employee to a leave case.

**Where the score and the hours disagree.** Paperwork chasing probably takes more time than the digest: about 8 hours a week across the desk (5 people, about 20 minutes a day, 5 days), against about 3 hours. Only B's share was timed. The digest still ranks first because its errors reach directors, the team asked for it, and it can be built with what they have. The one-point gap between ranks 2 and 3 rests on guesses, so don't read much into it.

## Considered and not ranked
- **Do nothing.** Costs about 3 hours every Monday, and a director said "if they're wrong I stop trusting all of it". Not recommended.
- **Fix the process only.** Worth doing now, whatever gets built, but not enough alone:
  - Give B the written on-hold rules. B not knowing them caused at least 2 of the 3 wrong digests. This costs almost nothing.
  - Try the export's hold date column instead of opening each on-hold case. If the column can be trusted, that saves up to about 40 minutes of the 3h05. The other 2h25 or so stays.
- **Reuse something from the library.** The library is empty, so there is nothing to reuse.
- **Build a dashboard.** This was the opening ask. Leadership already gets a Monday email, and the one director we spoke to reads two numbers in it. A dashboard would add a place to look without fixing the counts.

## Decision for Nick
Approve building rank 1, "Stop building the Monday digest by hand", as a small script on the coordinator's laptop, with A still reading the digest before it goes out. Ask the lead to share the written on-hold rules with B now, without waiting for the build.

Two things to know before you say yes:
- Approving this file also puts ranks 2 and 3 in the cross-team queue. Neither is ready to build. Both need more discovery first.
- `policies/sensitivity.md` now lists `local` for restricted data, so the hosting conflict noted in the brief no longer applies. The security contact agreed on 2027-01-12 to local only, with no files holding record data. The policy still needs that review recorded in `DECISIONS.md` before build.
