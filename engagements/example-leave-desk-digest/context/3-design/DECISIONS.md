# Decisions: Leave Desk Monday digest

Fictional example. The company, team and numbers are made up to test this workspace.

Statuses: `LOCKED` (Nick decided), `ACCEPTED-DEFAULT` (approved with the spec), `PROVISIONAL` (an agent picked it later), `OPEN`.

Nick hasn't decided any of these yet. Every entry is proposed, and takes effect when he approves the spec. "Asked for by" shows where the team already settled it.

## D-001: What to build, a script that prints the digest - ACCEPTED-DEFAULT
- Door: two-way
- Options considered: A) A script that prints text to paste. B) A dashboard, which was the opening ask. C) Written rules only, still counting by hand
- Decision: A
- Decided by: proposed for approval with the spec. Asked for by the lead, 2027-01-11
- Why: Directors already get a Monday email. The problem is the 3 hours and the wrong counts. B adds a place to look and holds restricted data somewhere new. C helps B but leaves most of the time; B gets the written rules this week anyway
- Revisit if: directors say the email doesn't answer their question

## D-002: Language, Python with the standard library only - ACCEPTED-DEFAULT
- Door: one-way
- Options considered: A) Python, no packages. B) A spreadsheet with formulas. C) PowerShell
- Decision: A
- Decided by: proposed for approval with the spec. Asked for by the lead, 2027-01-11
- Why: Every coordinator already has Python, and the lead wants no install beyond copying a folder. B means pasting names and leave type into a file that gets saved. C is one more thing to learn, with no gain
- Revisit if: the laptops lose Python, or have a version older than 3.8

## D-003: Hosting, the coordinator's laptop, and the security review - ACCEPTED-DEFAULT
- Door: one-way
- Options considered: A) `local`. B) `ticketing`. C) `warehouse`
- Decision: A
- Decided by: proposed for approval with the spec. Accepted by the lead and the security contact
- Why: The data is restricted, and `policies/sensitivity.md` allows `local` when the script runs for someone who already has the data, sends nothing, and writes no record-level data to disk. This does all three. B and C would put another copy of the data on a server, and nobody has asked for either
- Security review: the security contact agreed on 2027-01-12 to local only, with no files holding record data. The lead signed off on the script reading the export, provided it never writes names, IDs or leave type anywhere. Both came before this spec, so they cover those terms and not this design. The design adds nothing outside them. Approving the spec accepts that agreement as the review the policy requires
- Revisit if: the script ever needs to save, send or schedule anything. That needs a new security review

## D-004: Data, four fields in memory and nothing saved - ACCEPTED-DEFAULT
- Door: one-way
- Options considered: A) Keep only case number, status, hold date and due date, in memory. B) Read everything and remove the sensitive fields. C) Save weekly counts for trends
- Decision: A
- Decided by: proposed for approval with the spec
- Why: The export can't drop names, IDs or leave type, so the script must. Choosing what to keep is safer than choosing what to remove, because a new sensitive column is ignored automatically. Nobody asked for trends
- Revisit if: the lead asks for week-to-week trends. Saved counts alone would be internal data

## D-005: Integrations, JSON export in and pasted text out - ACCEPTED-DEFAULT
- Door: one-way
- Options considered: A) JSON file exported by hand. B) CSV file exported by hand. C) A direct connection to the case system
- Decision: A
- Decided by: proposed for approval with the spec. The lead said the JSON export is fine, 2027-01-11
- Why: IT said no to a login this year, which rules out C. One format is enough, and JSON has fewer ways to be misread than CSV
- Revisit if: the case system stops exporting JSON, or IT allows a login

## D-006: Access, no login in the script - ACCEPTED-DEFAULT
- Door: one-way
- Options considered: A) Rely on the case system login and the laptop login. B) Add a password to the script
- Decision: A
- Decided by: proposed for approval with the spec
- Why: Only someone who can already export the cases has anything to run it on. B protects nothing more
- Revisit if: anyone outside the desk needs to run it

## D-007: Counting rules as the team confirmed them - ACCEPTED-DEFAULT
- Door: two-way
- Options considered: A) The rules in SPEC section 5. B) Counting on-hold cases as late, as B did
- Decision: A
- Decided by: proposed for approval with the spec. Confirmed by the lead and coordinators on 2027-01-05, 2027-01-11 and 2027-01-13
- Why: These are the team's own rules, including the last open cases: `pending review` past its due date is late, and on hold with no due date is counted as on hold and also listed
- Revisit if: the lead changes a rule. Update the rule, test, README and version together

## D-008: Days late are calendar days - ACCEPTED-DEFAULT
- Door: two-way
- Options considered: A) Calendar days. B) Working days
- Decision: A
- Decided by: proposed for approval with the spec. This is our reading; the team didn't say it
- Why: The team confirmed calendar days for time on hold and uses the same 14-day line for both. The total late is the same either way; only the groups would move
- Revisit if: A's hand count puts cases in different groups during the first side-by-side Monday

## D-009: Stop with no digest when something can't be counted safely - ACCEPTED-DEFAULT
- Door: two-way
- Options considered: A) Stop and name the case. B) Skip the case and warn. C) Print the digest with a note
- Decision: A
- Decided by: proposed for approval with the spec. The team asked for this for an unknown status or a date that can't be read: "I'd rather have nothing than a wrong one"
- Why: We applied the same rule to problems the team didn't mention: a repeated or missing case number, a hold date after the digest date, a missing field, and an empty or broken file. Each would give a wrong count without anyone noticing
- Revisit if: stops happen often enough to threaten the 10am deadline

## D-010: Audit trail, the sent email - ACCEPTED-DEFAULT
- Door: two-way
- Options considered: A) The sent email, carrying the digest date and script version. B) A log file on the laptop
- Decision: A
- Decided by: proposed for approval with the spec
- Why: The email already records who sent which numbers, and when, and the lead's look back uses it. B adds a file to look after and tells us nothing more
- Revisit if: security asks for a record of every run

## D-011: Which lines show case numbers - ACCEPTED-DEFAULT
- Door: two-way
- Options considered: A) Case numbers for missing dates and holds over 14 days, counts only for late cases. B) Case numbers on every line. C) Counts only
- Decision: A
- Decided by: proposed for approval with the spec
- Why: The team wants missing dates listed so someone can fix them, and wants to see long holds. Nobody asked for a list of late cases, and it would make the email longer
- Revisit if: A wants late case numbers to check the count before sending

## D-012: No AI model - ACCEPTED-DEFAULT
- Door: two-way
- Options considered: A) Fixed rules in code. B) A model that reads the export and writes the bullets
- Decision: A
- Decided by: proposed for approval with the spec
- Why: Every rule is exact, and the same export must always give the same numbers. B would also send restricted data to a model
- Revisit if: the digest ever needs written commentary
