# Punchlist: Leave Desk Monday digest

Paths are relative to the project folder. Use made-up data only. Never put a real export in the project.

- [ ] Print the correct digest from a valid export
  - id: p01
  - type: feature
  - Scope: digest.py, test_digest.py
  - Context: SPEC sections 4 (flows 1 and 3), 5 and 14; D-002, D-004, D-005, D-007, D-008, D-010, D-011. Depends on nothing. Write tests T1 to T14, P1, P3, D1 and D2 first, with the data inside test_digest.py. Compare the T1 to T14 output with the exact text in SPEC section 4
  - Done when: `python -m unittest test_digest` and `python digest.py --help` exit 0
  - Proof: verifier output in .loop/artifacts/p01/
  - Test: test_digest.py

- [ ] Stop with a clear message and no digest when the export can't be counted safely
  - id: p02
  - type: feature
  - Scope: digest.py, test_digest.py
  - Context: SPEC sections 4 (flow 4), 6, 9 and 14; D-009. Depends on p01. Write tests S1 to S10 and P2 first. Messages name the case number and field, never the value, and there is no traceback
  - Done when: `python -m unittest test_digest` exits 0
  - Proof: verifier output in .loop/artifacts/p02/
  - Test: test_digest.py

- [ ] Write the one-page README a covering coordinator can follow alone
  - id: p03
  - type: feature
  - Scope: README.md, test_digest.py
  - Context: SPEC sections 4, 5, 6, 9 and 10. Depends on p02. Cover how to export and run it, the counting rules in plain words, what to do when it stops, redoing a past Monday with that Monday's export, deleting the export after sending, and counting by hand as the fallback. The test checks that README.md contains both commands from SPEC section 4 and names all three statuses
  - Done when: `python -m unittest test_digest` exits 0
  - Proof: verifier output in .loop/artifacts/p03/
  - Test: test_digest.py
