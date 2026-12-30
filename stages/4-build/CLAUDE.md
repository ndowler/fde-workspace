---
agent: build
outputs: build-log.md, review.md
---
# 4 Build

Hand the approved punchlist to the software factory and track it to green.

- **In:** `context/3-design/`.
- **Out:** a working repo, and `build-log.md`. The reviewer adds `review.md`.
- **Done when:** every punchlist item is closed, the verify command passes when you run it yourself, and the reviewer passes the result.

## Rules

- Hand off with `python fde.py factory <engagement> --repo <path>`. It needs `factory init` in that repo first. Nick starts factory runs, because they cost money.
- Act on "Worth knowing" in `context/3-design/review.md` too. The factory never sees that file, so check those points yourself after its run.
- Without the factory, build the punchlist here in order, one item at a time, and say so in the log.
- The product lives in its own repo. A small tool may live in a subfolder of `4-build/`.
- `verdict: pass` means you ran the verify command and it exited 0. Paste the last lines of its output.
- A change to the spec's scope or a locked decision goes back to stage 3: ask in `questions.md`.

## Never

- Edit a test to make it pass, or change the factory.
- Use real HR data. Generate synthetic data in the tests.

## Workflow checks

Keep every local deliverable under one product subfolder named by `repo` with `commit: in this folder`. For Git products use the absolute checkout path and full clean HEAD. Any product change needs fresh review.
