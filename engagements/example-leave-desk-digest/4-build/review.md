---
verdict: pass
reviewed: 66355fc50ba92a4f60681e06848579590e30737e0027d46228db9dd46639e201
---
# Review

## What I checked
I read the stage 4 rules, `build-log.md`, all three files in `leave-desk-digest/`, `policies/sensitivity.md`, and in `context/` the brief, baseline and everything from the design stage.

- **Verify command, run by me.** `python -m unittest test_digest` on Python 3.11.7: 25 tests, OK, exit 0. `python digest.py --help` exits 0 and says the file must be the export from that Monday.
- **Sample output.** The expected text in the test is the same as SPEC section 4, and the T1 to T14 data matches section 14.
- **Counting rules.** I compared the script with a separate count on 5 made-up exports of 61 cases. The late total, all listed case numbers and the over-14, no due date and no hold date counts matched every time. The late groups matched by eye.
- **Do the tests catch mistakes?** On a scratch copy I broke 8 rules one at a time: due today, both late group limits, the 14-day hold line, on hold never late, future hold date, repeated case number and missing field. The tests failed each time.
- **Stops.** I read S1 to S10 against the code and tried about 20 other bad inputs, including wrong value types, UTF-16 and Windows-encoded files, a folder instead of a file, dates with a time and text after the JSON. Each one either stopped with exit 1 and no digest, or is listed below. None gave a traceback.
- **Privacy.** No made-up name appeared in any output, including when it was the bad value. The script opens one file, for reading. It has no code that writes a file or uses the network, so it meets the policy's definition of `local`.
- **Design review points.** All five are handled as the log says. The tests also passed on a scratch copy with a renamed due date field and day-first dates.
- **README.** It covers everything p03 asks for, and its rules match SPEC section 5.

**Not confirmed:** the log says the tests passed on Python 3.8.20. That version isn't available here, so I only checked that both files parse as 3.8 syntax. I also can't confirm which tests were seen failing first. Nothing has run on a real export.

## Must fix
None

## Worth knowing
1. **A due date with a mistyped year counts as late without warning (`digest.py`, `read_date`).** `0227-01-10` is accepted and lands in "more than 14". The spec only stops on dates that can't be read, and the log lists this limit. Late cases are shown as counts only (D-011), so the coordinator can't see which case caused it. The side-by-side Monday is a good time to ask A whether late case numbers would help.
2. **An unreadable hold date stops the script even when the case isn't on hold.** This follows SPEC section 6, but the README says such a hold date "is ignored". A coordinator could be confused by the stop. The message still names the case and field.
3. **Counting by hand starts from a JSON file (`README.md`, "Not fixed in time for 10am?").** The README says to remove columns first but not how to get the export into a sheet. A does this today; B may not know how. Ask B to try it once before first use.
4. **Case numbers are printed exactly as they are (`digest.py`, `make_digest`).** A line break inside one would split a digest line, and `a1` and `A1` count as two cases. Both are unlikely, and reading the digest should catch the first.
5. **First use still depends on coordinator A and both laptops.** The field names, date format, layout and Python version are unconfirmed. The README lists these checks, and the deploy stage should not skip them.
