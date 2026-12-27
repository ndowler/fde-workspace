---
title: Side-by-side check before a script replaces a hand count (from a fictional example)
summary: Use before a team starts sending a script's numbers in place of ones they count by hand
kind: pattern
from: example-leave-desk-digest
proven_by: 1
---
# Side-by-side check before a script replaces a hand count (from a fictional example)

The one engagement behind `proven_by: 1` is made up, so no real team has used this yet.

## Use it when
A script is about to replace a count someone does by hand, and its tests have only seen made-up data. It also tests any rule you had to interpret yourself, such as calendar days or working days.

## How
1. The person who knows the rules counts by hand, then runs the script on the same export. Time both.
2. They compare every line, not just the total.
3. They explain every difference before deleting the export, because the check can't be repeated afterwards.
4. They send the hand count until the script passes: every line matches, or every difference is explained and the script was right.
5. They delete the export.

In the example this took two Mondays. The first matched on every line. On the second the counts differed, because the hand count had missed a case.

## Watch out for
- **Don't assume the hand count is right** when the two differ.
- **Time both counts.** The example didn't, so it couldn't separate the script's saving from time saved by dropping an old habit.
- **Don't keep an export that should have been deleted** just to repeat the check. Use the next one.
- **It doesn't cover later mistakes,** such as running an old file. Those need a step in the runbook.
