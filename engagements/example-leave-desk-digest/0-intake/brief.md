---
team: Leave Desk
sponsor: Leave Desk team lead
sensitivity: restricted
date: 2027-01-05
---
# Brief: Leave Desk

Fictional example. The company (Northwind Robotics), team and numbers are made up to test this workspace. The date above is the date of the call. Everything here comes from one 45-minute call with the team lead and two coordinators (A and B).

## The ask
- Team lead, opening the call: "we need a dashboard".
- Team lead, when asked what for: "leadership wants to know every Monday where things stand".

This is a team-level ask: the digest goes to the lead and three HR directors, and at least two coordinators have had to produce it.

## The problem underneath
**My reading, not the team's words:** leadership already gets a Monday answer. The trouble is what it costs to produce and that it is sometimes wrong. The on-hold counting rule lives in one coordinator's head.

What the call supports:

- **How it works today.** Coordinator A exports open cases from the case system, pastes them into a sheet, counts by status and by how late they are, writes 5-6 bullets, and emails the lead and three HR directors by 10am Monday.
- **Time.** A logged the last 4 Mondays: 3h10, 2h50, 3h20, 2h40 (average 3h00). When A is out, coordinator B does it, "closer to 4" hours (an estimate, not logged).
- **Knock-on.** Coordinator A: "I dread Mondays. I'm in at 7 just to do the digest and then I'm behind on real cases till Wednesday".
- **Errors.** The lead went back over the last 8 digests. 3 had a wrong count that a director noticed, usually on-hold cases counted as late.

Counting rules as described on the call (the on-hold rule was never written down, "A just knows"):

- Due today is not late.
- On hold waiting for the employee's paperwork is not late. If it has waited more than 14 days, it is shown in its own line.
- No due date: list the case so someone can fix it. Never guess the date. It is usually a typo.

Other pains raised, separate from the ask:

- **Chasing missing paperwork.** All 5 coordinators, daily, about 20 minutes each, copying and pasting from existing templates. Coordinator B: "it's nagging, that's the job, whatever".
- **Rebuilding the policy FAQ.** Twice a year after policy changes, about a week of work each time. Described as annoying, not dreaded.

## The team
- One lead and 5 coordinators. The lead runs the desk and owns its tools budget.
- They handle leave of absence cases for the whole company. About 60 cases are open on any Monday (last 4 exports: 58, 63, 61, 58).
- Systems: the case system, spreadsheets, email. All coordinators have Python on their laptops because of another tool.
- **Sponsor:** the team lead can say yes and will put their own time in.

## Data involved
- **The export** holds case number, status, opened date, hold date, due date, coordinator, leave type, employee name and employee ID.
- **The digest** needs only counts and case numbers. Leave type stays out because it can hint at health.
- **Why restricted:** the export ties named employees to a leave type, which can point to health. Names alone would be confidential and the digest's counts alone would be internal. The work starts from the export, so the higher level applies.

## Constraints and dates
- Wanted before the end of January 2027.
- The digest is due by 10am every Monday.
- Coordinator A reads it before it goes out: "I'm not emailing directors something I haven't looked at".
- Anything that keeps names is a non-starter for the lead. Running on a coordinator's laptop is acceptable to the lead.
- No API login to the case system. IT said not this year. A runs the export by hand, as JSON or CSV.
- **Conflict to settle before design:** `policies/sensitivity.md` allows only `ticketing` or `warehouse` hosting for restricted data, and requires a security review before build. It does not allow `local`, which is what the lead said is fine.

## What we don't know yet
- Whether the case system can export without employee name, employee ID and leave type. If it can, the sensitivity level could be reviewed.
- What the three directors use the digest for, and whether the current bullets answer it. None of them was on the call.
- The exact statuses in the export, and how "how late" is grouped in the digest.
- Whether the 14 days count from the hold date, and whether they are calendar or working days.
- Whether cases can be on hold for reasons other than employee paperwork, and how those count.
- Whether A's rules match what B does and what the lead and directors expect.
- How often B covers for A.
- Whether the benefits and onboarding desks really do the same kind of Monday email. So far this is only the lead's observation.
