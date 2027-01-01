# Decisions

Choices made while building. Nick approved the tree, the agent list and D-01 to D-07 on 2026-12-27.

| # | Decision | Why |
|---|---|---|
| D-01 | Stage rules live once in `stages/`, not in each engagement | Copies would drift |
| D-02 | Agents write only to their stage folder; `advance` copies finished files to `context/<stage>/` | Resolves "writes only its own folder" against "produces the next stage's input". The copy also marks the stage finished, so there is no separate state |
| D-03 | `approve` needs a Claude Code permission prompt and records a fingerprint | A prompt can't be skipped by prose. Editing an approved file voids the approval |
| D-04 | The factory bridge copies the design files into the product repo and appends open items to the factory queue file | Uses the factory's documented queue format and changes nothing in the factory |
| D-05 | `public/` holds drafts only. Published versions go to the separate personal repo | Keeps confidential and public material physically apart |
| D-06 | No schedule is installed | Headless runs work, but starting them is Nick's call |
| D-07 | This public repo holds fictional data only. Real engagements live in a private clone on a work machine | Nothing confidential can be pushed here by accident if it never lives here |
| D-08 | One Python file, standard library only | Runs on any machine with Python 3.9+ |
| D-09 | Exit criteria are generic: an output must exist, keep its template's headings and frontmatter keys, and have no unfilled `{{...}}` | Adding a heading or key to a template adds an exit criterion. No second list to maintain |
| D-10 | Agent messages are blocked, not prompted. Nick sends approved messages himself | "No autonomous outbound communication" |
| D-11 | A deeper item from an approved build order starts with `new-engagement --after <engagement>` | Reuses the intake, discovery and approved ranking instead of repeating them |
| D-12 | PROVISIONAL: the metrics in `evidence/success-metrics.md` are placeholders | Each user sets their own |
| D-13 | PROVISIONAL: `policies/sensitivity.md` sets which hosting each level allows. `local` is allowed at every level because it keeps nothing | Each user confirms them against company policy. The first example run showed that leaving `local` out blocked the least exposed option |
| D-14 | Engagements named `example-...` show in `status.md` but stay out of `queue.md` | Made-up work should not compete with real work |
| D-15 | Two rules added to `stages/5-deploy/CLAUDE.md`: undetectable limits become runbook steps, and the runbook is corrected and re-approved before the stage closes | Proposed by the example's harvest, accepted by Nick on 2026-12-27 |

## Changes following the portfolio review

These decisions supersede the earlier workflow where they differ.

- **D-16.** Approval ranks work. A separate `start` decision reserves delivery capacity. Start with one discovery and one delivery slot. These defaults can be tuned after observing wait times.
- **D-17.** Stop, simplify, enable, reuse and build have distinct purposes. Only build includes software delivery. A second candidate requires its own baseline and sensitivity assessment.
- **D-18.** Reviewed local product bytes or a clean Git revision travel with production approval. Attachments travel with message approval. Legacy messages require explicit attachment declarations. The example's simulated fingerprints are test data.
- **D-19.** Only declared outputs enter handoffs. Intake accepts a reviewed local extract. Real restricted work waits on a policy reference and restricted designs need a dated review.
- **D-20.** Record open commitments and FDE effort outside stage snapshots. Measure the underlying problem and the process-only alternative. Revisit interim results even after harvest.

## Local page

Where the brief left a choice open, the simpler option was taken.

- **D-21.** `gui.py` replaces the original "No custom UI" rule. The rest of that rule stands: no database, files and git only. It is a second file next to `fde.py`, standard library only, and needs Python 3.10 or newer (D-08).
- **D-22.** Specs, messages and build orders can't be edited in the page (the [DECIDE] default). Request changes writes to `changes.md`, the stage agent ticks the item, and an open item blocks approval. A message with an open request leaves the list of approvals until then.
- **D-23.** `status()` writes down what `survey()` finds, and the page shows the same `survey()`. Lines for Nick carry their kind, so the page never reads commands or text back.
- **D-24.** A decision form carries two fingerprints: the one `approve` logs, and one over everything on show, such as `review.md` and attachments. Either one changing refuses the click. Each form also works only once, so a double click can't approve or post twice.
- **D-25.** Every write by `fde.py` now replaces the file in one step.
- **D-26.** Closing a follow-up whose wording matches another open one is refused, because evidence could land on the wrong row. `effort` refuses future dates.
- **D-27.** An extract the form can't rebuild exactly, such as a hand-written one, is edited as one text box so nothing is lost. A draft can have gaps; a reviewed extract needs team, sponsor role, task and what goes wrong. Counts stay optional.
- **D-28.** The file list covers stage outputs, outboxes, playbooks, attachments, handed-off copies and the engagement's records. Product source under `4-build/` and data files aren't listed.
- **D-29.** A run that ends normally but leaves work open is shown as "Ended with work left", beside waiting, finished, stopped and failed.
- **D-30.** The weekly summary leaves out examples and says how many open follow-ups have no date.
