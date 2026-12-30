"""FDE workflow stress tests. All engagements and product edits live in temporary folders."""
import shutil
import subprocess
import sys
import unittest

import fde
import test_fde


class Scenarios(unittest.TestCase):
    def setUp(self):
        self.w = test_fde.Workspace()
        self.addCleanup(self.w.doCleanups)
        self.w.setUp()
        self.home = self.w.tmp
        self.daily = self.home / "portfolio/decisions-needed.md"
        self.queue = self.home / "portfolio/queue.md"

    def example(self):
        name = "example-leave-desk-digest"
        return shutil.copytree(test_fde.REPO / "engagements" / name, self.home / "engagements" / name)

    def test_changed_product_fails_even_when_log_is_unchanged(self):
        eng = self.example()
        self.w.ok("reopen", eng.name, "4")
        app = eng / "4-build/leave-desk-digest"
        cmd = [sys.executable, "-B", "-m", "unittest", "test_digest.Counting.test_t1_to_t14_match_the_spec"]
        subprocess.run(cmd, cwd=app, check=True, capture_output=True)
        self.assertEqual(fde.check(eng, "4-build"), ([], []))
        src = app / "digest.py"
        fde.write(src, fde.read(src).replace("LONG_HOLD_DAYS = 14", "LONG_HOLD_DAYS = 21"))
        result = subprocess.run(cmd, cwd=app, capture_output=True)
        self.assertIn(b"AssertionError", result.stderr)
        self.w.refuses("advance", eng.name, because="review again")

    def test_reapproved_build_same_release_docs_requires_new_production_approval(self):
        w = self.w
        w.up_to("6-adopt")
        old = fde.read(w.eng / "5-deploy/verification.md")
        w.ok("reopen", w.name, "4")
        fde.write(w.eng / "4-build/app/run.py", "print(2)")
        w.review("4-build")
        w.ok("advance", w.name)
        src = next(w.eng.glob("_archive/*/5-deploy"))
        for doc in ("release-notes.md", "runbook.md"):
            shutil.copy2(src / doc, w.eng / "5-deploy" / doc)
        w.refuses("advance", w.name, because="approve the production")
        w.ok("approve", w.name, "5", "--said", "fictional new release")
        fde.write(w.eng / "5-deploy/verification.md", old)
        w.refuses("advance", w.name, because="verify again")
        w.output("5-deploy", "release-notes.md", target="local")
        w.refuses("advance", w.name, because="target must match")
        fde.write(w.eng / "4-build/app/run.py", "print(3)")
        w.refuses("advance", w.name, because="reopen 4-build")

    def test_guide_is_part_of_message_approval(self):
        eng = self.example()
        folder = eng / "6-adopt"
        self.assertFalse(fde.outbox(eng, folder))
        fde.write(folder / "playbooks/first-digest-with-a.md", "Changed training instructions")
        self.assertEqual(fde.outbox(eng, folder), ["6-adopt/outbox/3-coordinator-b.md"])
        self.w.ok("status")
        self.assertIn("3-coordinator-b.md", fde.read(self.daily))

    def test_worked_example_still_meets_every_stage_gate(self):
        eng = self.example()
        for stage, config in fde.stages().items():
            with self.subTest(stage=stage):
                fixes, asks = fde.check(eng, stage)
                if stage == "3-design":  # system names were made generic after this review, see README
                    fixes = [f for f in fixes if f != "review.md is for an older version; review again"]
                self.assertEqual((fixes, asks), ([], []))
                self.assertEqual(sorted(fde.words(config["outputs"])),
                                 sorted(p.name for p in (eng / "context" / stage).iterdir()))

    def test_finished_cannot_advance(self):
        eng = self.example()
        self.w.ok("check", eng.name)
        self.assertNotIn("ready to advance", self.w.out.getvalue())
        self.w.refuses("advance", eng.name, because="finished")

    def test_post_harvest_support_and_commitments(self):
        eng = self.example()
        fde.write(eng / "7-operate/questions.md", "- [ ] Who owns the new support issue?\n")
        self.w.ok("status")
        daily = fde.read(self.daily)
        self.assertIn("Who owns the new support issue?", daily)
        self.assertIn("2027-03-22", daily)
        self.assertNotIn("Confirm old export removed", daily)
        self.assertIn("benefits lead", daily)

    def test_second_candidate_needs_its_own_baseline(self):
        w = self.w
        w.up_to("2-prioritize")
        self.rank("Digest", "Chasing")
        w.refuses("start", w.name, "--candidate", "Chasing", "--route", "build", "--said", "yes",
                  because="own baseline")
        w.ok("new-engagement", "Leave Desk", "--name", "chasing", "--after", w.name, "--candidate", "Chasing")
        child = self.home / "engagements/leave-desk-chasing"
        self.assertFalse(list((child / "context").glob("*/*.md")))
        self.assertEqual(fde.current(child), "0-intake")

    def test_public_scan_error_does_not_hide_intake(self):
        (self.home / "policies/denylist.txt").rename(self.home / "empty")
        fde.write(self.home / "public/story.md", "An unreviewed draft")
        fde.write(self.w.eng / "0-intake/questions.md", "- [ ] Who is our sponsor?")
        self.w.ok("status")
        self.assertIn("Who is our sponsor?", fde.read(self.daily))
        self.assertIn("denylist.txt is missing", fde.read(self.daily))
        self.w.refuses("approve", "public", "story.md", "--said", "yes", because="missing")

    def rank(self, first, second, high=False):
        w = self.w
        top, next_ = ("5 | 5 | 5 | 5 | 1 | 19", "4 | 5 | 5 | 5 | 1 | 18") if high else (
            "3 | 3 | 3 | 2 | 2 | 9", "2 | 2 | 3 | 2 | 2 | 7")
        w.order(f"| 1 | {first} | {top} |", f"| 2 | {second} | {next_} |")
        w.ok("approve", w.name, "2", "--said", "agree on order only")
        w.ok("advance", w.name)
        self.assertEqual(fde.current(w.eng), "queued")

    def test_three_teams_compete_and_process_change_completes_without_software(self):
        w = self.w
        w.up_to("2-prioritize")
        self.rank("Digest", "Chasing")
        for team, task in [("Onboarding", "Remove duplicate signoff"), ("Benefits", "Replace inbox")]:
            w.ok("new-engagement", team)
            w.name = team.lower() + "-first"
            w.eng = self.home / "engagements" / w.name
            fde.write(w.eng / "0-intake/extract.md", "---\nreviewed: yes\n---\nReviewed fixture")
            w.output("0-intake", "brief.md", team=team, sensitivity="internal")
            w.ok("advance", w.name)
            w.output("1-discover", "baseline.md", candidate=task, outcome="Wednesday backlog")
            w.output("1-discover", "pain-map.md")
            w.ok("advance", w.name)
            self.rank(task, "FAQ", high=team == "Onboarding")
        queue = fde.read(self.queue)
        self.assertIn("| 1 | Remove duplicate signoff | Onboarding | 19 |", queue)
        self.assertIn("| 2 | FAQ | Onboarding | 18 |", queue)
        self.assertEqual(queue.count("--candidate"), 6)
        w.ok("start", "onboarding-first", "--candidate", "Remove duplicate signoff", "--route", "simplify",
             "--said", "Remove the redundant team approval")
        w.refuses("start", "leave-desk-first", "--candidate", "Digest", "--route", "build", "--said", "go",
                  because="delivery capacity full")
        w.ok("start", "benefits-first", "--candidate", "Replace inbox", "--route", "stop", "--said", "No unmet need")
        self.assertIsNone(fde.current(w.eng))
        w.name = "onboarding-first"
        w.eng = self.home / "engagements" / w.name
        fde.write(w.eng / "effort.md", fde.EFFORT + "| 2027-01-02 | 120 | 3 | 1 |\n")
        for stage in ("6-adopt", "7-operate", "8-measure", "9-harvest"):
            self.assertEqual(fde.current(w.eng), stage)
            w.finish(stage)
        self.assertIsNone(fde.current(w.eng))
        self.assertFalse((w.eng / "context/3-design").exists())
        metrics = fde.read(self.home / "portfolio/effort.md")
        self.assertIn("120 | 3 | 1 | 1 | 4 | 2.00 | yes", metrics)
        self.assertIn("1/1 (100%)", metrics)
        w.ok("start", "leave-desk-first", "--candidate", "Digest", "--route", "build", "--said", "Start now")

    def test_discovery_limit_and_minimal_handoff(self):
        w = self.w
        path = w.eng / "0-intake"
        fde.write(path / "extract.md", "---\nreviewed: no\n---\nTeam-level extract")
        w.output("0-intake", "brief.md", team="Leave Desk", sensitivity="internal")
        w.refuses("advance", w.name, because="human redaction")
        fde.write(path / "extract.md", "---\nreviewed: yes\n---\nTeam-level extract")
        w.ok("advance", w.name)
        self.assertEqual([p.name for p in (w.eng / "context/0-intake").iterdir()], ["brief.md"])
        w.ok("new-engagement", "Team Two")
        second = self.home / "engagements/team-two-first/0-intake"
        shutil.copy2(path / "brief.md", second)
        fde.write(second / "transcript.md", "Fictional input")
        w.refuses("advance", "team-two-first", because="reviewed extract")
        (second / "transcript.md").rename(self.home / "removed")
        w.refuses("advance", "team-two-first", because="supply a reviewed")
        shutil.copy2(path / "extract.md", second)
        w.refuses("advance", "team-two-first", because="discovery capacity full")

    def test_reuse_and_training_skip_build_but_keep_adoption(self):
        w = self.w
        w.up_to("2-prioritize")
        self.rank("Digest", "Chasing")
        for route in ("reuse", "enable"):
            w.ok("start", w.name, "--candidate", "Digest", "--route", route, "--said", route)
            self.assertEqual(fde.current(w.eng), "6-adopt")
            w.refuses("advance", w.name, because="enablement-plan.md is missing")
            w.ok("reopen", w.name, "2")
            self.assertFalse((w.eng / "selection.md").exists())
            w.ok("advance", w.name)

    def test_restricted_policy_and_review_needed(self):
        w = self.w
        w.output("0-intake", "brief.md", team="Leave Desk", sensitivity="restricted")
        w.refuses("advance", w.name, because="restricted_policy_reference")
        policy = self.home / "policies/sensitivity.md"
        fde.write(policy, fde.read(policy).replace("reference: pending", "reference: fixture 2027-01-01"))
        w.ok("advance", w.name)
        w.finish("1-discover")
        w.finish("2-prioritize")
        w.output("3-design", "SPEC.md", candidate="Digest", hosting="local")
        w.output("3-design", "DECISIONS.md")
        w.output("3-design", "PUNCHLIST.md")
        w.review("3-design")
        w.refuses("approve", w.name, "3", "--said", "test", because="security review")

    def test_impact_must_match_outcome_and_schedule_recheck(self):
        w = self.w
        w.up_to("8-measure")
        for outcome, problem in (("Time to email", "original baseline"), ("Wednesday backlog", "commitments.md")):
            w.output("8-measure", "impact.md", outcome=outcome, hours_returned="unmeasured",
                     team_owned="unmeasured", follow_up="Check the backlog")
            w.refuses("advance", w.name, because=problem)
        fde.write(w.eng / "commitments.md", fde.COMMITMENTS + "| Check the backlog | Team lead | Next Wednesday | |\n")
        w.ok("advance", w.name)
        self.assertIn("Next Wednesday", fde.read(self.daily))

    def test_ticket_routed_to_live_process_with_local_fixtures(self):
        w = self.w
        w.up_to("2-prioritize")
        self.rank("Digest", "Chasing")
        w.ok("start", w.name, "--candidate", "Digest", "--route", "enable", "--said", "Train")
        w.finish("6-adopt")
        w.finish("7-operate")
        server = w.tickets("| jira:HR | leave-desk-first |\n| gitlab:hr/app | leave-desk-first |\n")
        server.issues = {"jira:HR-5": [], "gitlab:hr/app#15": []}
        w.ok("pull")
        self.assertEqual(set(fde.tickets_in(w.eng / "7-operate/tickets.md")), set(server.issues))
        self.assertNotIn("SECRET-TEXT", w.everything_saved())

    def test_external_product_must_match_clean_git_commit(self):
        repo = self.home / "checkout"
        repo.mkdir()
        def git(*args):
            return subprocess.check_output(["git", "-c", "core.fsmonitor=false", "-C", str(repo), *args], text=True).strip()
        git("init", "-q")
        git("config", "core.autocrlf", "false")
        fde.write(repo / "app.py", "print(1)\n")
        git("add", "app.py")
        git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
        self.w.output("4-build", "build-log.md", repo=str(repo), commit=git("rev-parse", "HEAD"), verdict="pass")
        self.w.ok("digest", self.w.name, "4")
        fde.write(repo / "app.py", "print(2)\n")
        self.w.refuses("digest", self.w.name, "4", because="clean checkout")


if __name__ == "__main__":
    unittest.main()
