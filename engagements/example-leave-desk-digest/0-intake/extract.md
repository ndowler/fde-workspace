---
reviewed: yes
---
FICTIONAL. Simulated review of a made-up team and numbers for workspace testing.

Team-level extract, call with the Leave Desk, 2027-01-05, 45 min
On the call: team lead (runs the desk, owns the budget for tools), two coordinators

- desk = lead + 5 coordinators. handles leave of absence cases for the whole (made up) company, "Northwind Robotics"
- lead opened with: "we need a dashboard". asked what for. "leadership wants to know every Monday where things stand"
- turns out one coordinator builds a "Monday digest" by hand. exports open cases from the case system, pastes into a sheet, counts by status and by how late they are, writes 5-6 bullets, emails it to lead + 3 HR directors by 10am
- coordinator A: "I dread Mondays. I'm in at 7 just to do the digest and then I'm behind on real cases till Wednesday"
- takes A about 3 hours each Monday, A logged it for the last 4 weeks: 3h10, 2h50, 3h20, 2h40. when A is out coordinator B does it, "closer to 4"
- about 60 open cases in the export on any Monday (last 4: 58, 63, 61, 58)
- errors: lead went back over the last 8 digests before the call. 3 had a wrong count that a director noticed. usually cases on hold counted as late
- on hold cases are a mess. a case waiting on the employee's paperwork isn't late, but if it has been waiting more than 14 days they do want to see it, in its own line. nobody wrote this down, A just knows
- cases with no due date: A looks them up and usually it's a typo. wants them listed so someone can fix them, never guessed
- due today = not late
- second pain: chasing people for missing paperwork. all 5 coordinators do it daily, about 20 min each. templates exist, they copy paste. coordinator B: "it's nagging, that's the job, whatever"
- third: twice a year they rebuild the policy FAQ after the policy changes. a week of work each time. annoying, nobody dreads it
- export has case number, status, opened date, hold date, due date, coordinator, leave type, employee name, employee id. digest itself only needs counts and case numbers. leave type can hint at health stuff so it stays out
- the export comes out of the case system as JSON or CSV, A runs it. nobody on the desk can get an API login, IT said not this year
- lead: anything that keeps names is a non starter. fine if it runs on the coordinator's laptop. they all have Python because of another tool
- A wants to read it before it goes out. "I'm not emailing directors something I haven't looked at"
- lead will put own time in, can say yes, wants it before the end of January
- other HR desks (benefits, onboarding) do the same kind of Monday email, lead has seen them
- systems: case system, spreadsheets, email. no AI needed as far as I can see. ask was "dashboard", what they need is the Monday email without the 3 hours
