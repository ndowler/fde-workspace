"""Checks for fde.py: every gate stops, every stage closes only when it should. Run: python test_fde.py"""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, unquote, urlparse

import fde

REPO = Path(__file__).resolve().parent
ORDER = "| Rank | Candidate | Pain | Frequency | Feasibility | Reuse | Sensitivity | Score |\n|---|---|---|---|---|---|---|---|\n"


def fill(text, **values):
    """A template with every blank filled, frontmatter keys set from values."""
    for k, v in values.items():
        text = re.sub(rf"(?m)^{k}: .*$", lambda _: f"{k}: {v}", text, count=1)
    return re.sub(r"\{\{.*?\}\}", "filled", text)


class FakeTickets(BaseHTTPRequestHandler):
    """Just enough GitLab and Jira Cloud. issues and notes are {ticket id: ...}; the text always says SECRET-TEXT."""
    def do_GET(self):
        url, s = urlparse(self.path), self.server
        q, path = {k: v[0] for k, v in parse_qs(url.query).items()}, url.path
        s.logins.add(self.headers.get("PRIVATE-TOKEN") or self.headers.get("Authorization"))
        if s.broken:
            self.send_response(s.broken)
            self.send_header("Location", "/elsewhere")
            self.end_headers()
            return
        page = int(q.get("page", 1)) - 1
        if path == "/api/v4/issues":
            assert (q["scope"], q["state"], q["labels"]) == ("all", "opened", "fde")
            refs = [r for r in s.issues if r.startswith("gitlab:")][page:page + 1]  # one per page
            return self.say([{"references": {"full": r[7:]}, "web_url": f"http://gl/{r[7:]}", "issue_type": "issue", "labels": ["fde", "bug|\n"],
                              "title": "SECRET-TEXT", "created_at": "2026-12-01T00:00:00Z"} for r in refs])
        if path == "/rest/api/2/search/jql":
            refs, at = [r for r in s.issues if r.startswith("jira:")], int(q.get("nextPageToken", 0))
            body = {"issues": [{"key": r[5:], "fields": {"issuetype": {"name": "Task"}, "labels": ["fde"], "created": "2026-12-02T00:00:00.000+0000"}} for r in refs[at:at + 1]]}
            return self.say({**body, "isLast": True} if at + 1 >= len(refs) else {**body, "isLast": False, "nextPageToken": str(at + 1)})
        ref, notes = self.ticket()
        if path.endswith("/notes"):
            return self.say([{"id": i, "body": b, "system": b == "closed", "created_at": "2026-12-03T00:00:00Z", "author": {"id": 5}} for i, b in notes[page:page + 1]])
        if path.endswith("/comment"):
            at = int(q["startAt"])
            return self.say({"total": len(notes), "comments": [{"id": str(i), "body": b, "created": "2026-12-03T00:00:00.000+0000", "author": {"accountId": "a"}} for i, b in notes[at:at + 1]]})
        if ref.startswith("gitlab:"):
            return self.say({"title": "SECRET-TEXT", "description": None, "author": {"id": 5}})
        self.say({"fields": {"summary": "SECRET-TEXT", "description": "why", "reporter": None}})

    def do_POST(self):
        ref, notes = self.ticket()
        notes.append((max([i for i, _ in notes], default=100) + 1, json.loads(self.rfile.read(int(self.headers["Content-Length"])))["body"]))
        self.say({"id": notes[-1][0] if ref.startswith("gitlab:") else str(notes[-1][0])}, 201)

    def ticket(self):
        m = re.match(r"/api/v4/projects/([^/]+)/issues/(\d+)|/rest/api/2/issue/([^/]+)", urlparse(self.path).path)
        ref = f"jira:{m[3]}" if m[3] else f"gitlab:{unquote(m[1])}#{m[2]}"
        return ref, self.server.issues[ref]

    def say(self, data, code=200):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, *args):
        pass


class Workspace(unittest.TestCase):
    def tickets(self, project_map="", **issues):
        """Start the fake server with these tickets and map projects to engagements."""
        server = HTTPServer(("127.0.0.1", 0), FakeTickets)
        server.issues, server.logins, server.broken = {}, set(), None
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close), self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}"
        env = mock.patch.dict(os.environ, GITLAB_URL=url, GITLAB_TOKEN="gl", JIRA_URL=url + "/", JIRA_EMAIL="me", JIRA_TOKEN="jt")
        env.start(), self.addCleanup(env.stop)
        fde.write(self.tmp / "policies/tickets.md", "| Project | Send to |\n|---|---|\n" + project_map)
        return server

    def everything_saved(self):
        return "".join(fde.read(p) for p in self.tmp.rglob("*.md"))

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        for d in ("stages", "policies", "library/templates", "evidence/templates", "public/templates"):
            shutil.copytree(REPO / d, self.tmp / d)
        fde.write(self.tmp / "policies/denylist.txt", "secret-project\n")
        old = fde.ROOT
        fde.ROOT = self.tmp
        self.addCleanup(setattr, fde, "ROOT", old)
        self.run_("new-engagement", "Leave Desk")
        self.name, self.eng = "leave-desk-first", self.tmp / "engagements/leave-desk-first"
        fde.write(self.eng / "0-intake/extract.md", "---\nreviewed: yes\n---\nReviewed fixture")

    def run_(self, *args):
        self.out = io.StringIO()
        with contextlib.redirect_stdout(self.out), contextlib.redirect_stderr(self.out):
            return fde.main(list(args))

    def refuses(self, *args, because):
        self.assertEqual(self.run_(*args), 1, self.out.getvalue())
        self.assertIn(because, self.out.getvalue())

    def ok(self, *args):
        self.assertEqual(self.run_(*args), 0, self.out.getvalue())

    def output(self, stage, name, **values):
        fde.write(self.eng / stage / name, fill(fde.read(self.tmp / "stages" / stage / "templates" / name), **values))

    def review(self, stage, verdict="pass"):
        self.ok("digest", self.name, stage)
        self.output(stage, "review.md", verdict=verdict, reviewed=self.out.getvalue().strip())

    def order(self, *rows):
        self.output("2-prioritize", "build-order.md")
        p = self.eng / "2-prioritize/build-order.md"
        fde.write(p, re.sub(r"\| Rank .*?\n\n", ORDER + "".join(r + "\n" for r in rows) + "\n", fde.read(p), flags=re.S))

    def finish(self, stage):
        """Do a stage properly, including Nick's part."""
        if stage == "0-intake":
            self.output(stage, "brief.md", team="Leave Desk", sensitivity="internal")
        elif stage == "1-discover":
            self.output(stage, "baseline.md", candidate="Digest", outcome="Wednesday backlog")
            self.output(stage, "pain-map.md")
        elif stage == "2-prioritize":
            self.order("| 1 | Digest | 5 | 4 | 4 | 4 | 2 | 15 |", "| 2 | Chasing | 3 | 4 | 3 | 3 | 2 | 11 |")
        elif stage == "4-build":
            fde.write(self.eng / stage / "app/run.py", "print(1)")
            self.output(stage, "build-log.md", repo="app", commit="in this folder", verdict="pass")
        elif stage == "5-deploy":
            self.output(stage, "release-notes.md", target="hub")
            self.output(stage, "runbook.md")
        elif stage == "8-measure":
            self.output(stage, "impact.md", outcome="Wednesday backlog", hours_returned="4", team_owned="yes", follow_up="none")
        elif stage == "3-design":
            self.output(stage, "SPEC.md", candidate="Digest", hosting="hub")
            self.output(stage, "DECISIONS.md")
            self.output(stage, "PUNCHLIST.md")
        else:
            for f in fde.words(fde.stages()[stage]["outputs"]):
                if f != "review.md":
                    self.output(stage, f, verdict="pass")
        if "review.md" in fde.stages()[stage]["outputs"]:
            self.review(stage)
        if fde.stages()[stage].get("gate"):
            self.refuses("advance", self.name, because="approve the")
            self.ok("approve", self.name, stage, "--said", "yes, go")
        if stage == "5-deploy":
            self.ok("digest", self.name, "5")
            self.output(stage, "verification.md", verdict="pass", release=self.out.getvalue().strip())
        self.ok("advance", self.name)
        if stage == "2-prioritize":
            self.ok("start", self.name, "--candidate", "Digest", "--route", "build", "--said", "Start the digest")

    def up_to(self, last):
        for s in fde.stages():
            if s == last:
                return
            self.finish(s)

    def test_all_ten_stages(self):
        self.assertEqual(len(fde.stages()), 10)
        self.up_to(None)
        self.assertIsNone(fde.current(self.eng))
        self.assertIn("| leave-desk-first | finished | internal |", fde.read(self.tmp / "portfolio/status.md"))
        self.refuses("advance", self.name, because="finished")

    def test_blank_template_never_passes(self):
        for stage, spec in fde.stages().items():
            for f in fde.words(spec["outputs"]):
                t = self.tmp / "stages" / stage / "templates" / f
                self.assertTrue(fde.incomplete(t, t), f"{stage}/{f}")

    def test_missing_baseline_blocks(self):
        self.finish("0-intake")
        self.output("1-discover", "pain-map.md")
        self.output("1-discover", "baseline.md", error_rate="unknown")
        self.refuses("advance", self.name, because="needs `error_rate:`")

    def test_lost_heading_and_open_question_block(self):
        self.output("0-intake", "brief.md", sensitivity="internal")
        p = self.eng / "0-intake/brief.md"
        fde.write(p, fde.read(p).replace("## Data involved", ""))
        fde.write(self.eng / "0-intake/questions.md", "- [ ] Who is the sponsor?\n- [x] done\n")
        self.refuses("advance", self.name, because="lost the heading")
        self.assertIn("Nick: answer: Who is the sponsor?", self.out.getvalue())
        self.ok("status")
        self.assertIn("Who is the sponsor?", fde.read(self.tmp / "portfolio/decisions-needed.md"))

    def test_unsafe_files_block(self):
        self.output("0-intake", "brief.md", sensitivity="internal")
        for name, text in (("people.csv", "x"), ("notes.md", "ssn 123-45-6789"), ("sub/k.txt", "ghp_" + "a" * 30)):
            p = self.eng / "0-intake" / name
            fde.write(p, text)
            self.refuses("advance", self.name, because=p.name)
            self.ok("archive", str(p))
        self.ok("advance", self.name)

    def test_wrong_score_or_order_blocks(self):
        self.finish("0-intake"), self.finish("1-discover")
        self.order("| 1 | A | 5 | 5 | 5 | 5 | 1 | 20 |")
        self.refuses("advance", self.name, because="score should be 19")
        self.order("| 1 | A | 1 | 1 | 1 | 1 | 1 | 3 |", "| 2 | B | 5 | 5 | 5 | 5 | 1 | 19 |")
        self.refuses("advance", self.name, because="highest first")

    def test_editing_after_approval_voids_it(self):
        self.up_to("2-prioritize")
        self.order("| 1 | Digest | 5 | 4 | 4 | 4 | 2 | 15 |")
        self.ok("approve", self.name, "prioritize", "--said", "yes")
        p = self.eng / "2-prioritize/build-order.md"
        fde.write(p, fde.read(p) + "\nsneaky\n")
        self.refuses("advance", self.name, because="approve the build order")

    def test_spec_needs_hosting_candidate_and_fresh_passing_review(self):
        self.up_to("3-design")
        for f in ("DECISIONS.md", "PUNCHLIST.md"):
            self.output("3-design", f)
        self.output("3-design", "SPEC.md", candidate="Something else", hosting="laptop")
        self.refuses("advance", self.name, because="review.md is missing")
        self.review("3-design")
        self.refuses("approve", self.name, "3", "--said", "yes", because="should be 'Digest'")
        self.assertIn("hosting 'laptop' is not allowed", self.out.getvalue())
        self.output("3-design", "SPEC.md", candidate="Digest", hosting="hub")
        self.refuses("approve", self.name, "3", "--said", "yes", because="review again")
        self.review("3-design", "fix")
        self.refuses("approve", self.name, "3", "--said", "yes", because="verdict: fix")
        self.review("3-design")
        self.ok("approve", self.name, "3", "--said", "yes")

    def test_production_gate_comes_before_verification(self):
        self.up_to("5-deploy")
        self.output("5-deploy", "release-notes.md", target="hub"), self.output("5-deploy", "runbook.md")
        self.refuses("advance", self.name, because="approve the production deployment")
        self.ok("approve", self.name, "5", "--said", "ship it")
        self.refuses("advance", self.name, because="verification.md is missing")

    def test_outbox_message_waits_for_nick(self):
        self.up_to("6-adopt")
        self.output("6-adopt", "enablement-plan.md")
        fde.write(self.eng / "6-adopt/outbox/invite.md", "---\nto: team\nchannel: email\nsubject: invite\nattachments: none\n---\nhello")
        self.refuses("advance", self.name, because="approve sending")
        self.ok("approve", self.name, "6-adopt/outbox/invite.md", "--said", "send it")
        self.ok("advance", self.name)

    def test_public_gate(self):
        draft = self.tmp / "public/story.md"
        fde.write(draft, "The Secret-Project story")
        self.refuses("approve", "public", "story.md", "--said", "ok", because="denylist entry 1")
        fde.write(draft, "Prep fell by 40%")
        self.refuses("approve", "public", "story.md", "--said", "ok", because="story.md is missing")
        self.ok("digest", "public", "story.md")
        fde.write(self.tmp / "public/reviews/story.md", fill(fde.read(self.tmp / "public/templates/review.md"), verdict="pass", reviewed=self.out.getvalue().strip()))
        self.ok("status")
        self.assertIn("Figures in it: 40%", fde.read(self.tmp / "portfolio/decisions-needed.md"))
        self.ok("approve", "public", "story.md", "--said", "publish it")
        self.assertIn("Nothing is waiting", fde.read(self.tmp / "portfolio/decisions-needed.md"))
        fde.write(draft, "Prep fell by 90%")
        self.refuses("approve", "public", "story.md", "--said", "ok", because="review again")
        fde.write(self.tmp / "policies/denylist.txt", "# only comments\n")
        self.refuses("scan", str(draft), because="no entries")

    def test_queue_and_next_candidate(self):
        self.up_to("3-design")
        self.ok("status")
        queue = fde.read(self.tmp / "portfolio/queue.md")
        self.assertNotIn("| Digest |", queue)
        self.assertIn("| 1 | Chasing | Leave Desk | 11 |", queue)
        self.assertIn('--candidate "Chasing"', queue)
        self.refuses("new-engagement", "Leave Desk", "--name", "chasing", "--after", self.name, because="--candidate must be one of")
        self.ok("new-engagement", "Leave Desk", "--name", "chasing", "--after", self.name, "--candidate", "Chasing")
        nxt = self.tmp / "engagements/leave-desk-chasing"
        self.assertEqual((fde.current(nxt), fde.chosen_candidate(nxt)), ("0-intake", "Chasing"))
        self.assertNotIn("Chasing", fde.read(self.tmp / "portfolio/queue.md"))
        self.assertFalse((nxt / "context/1-discover").exists())
        nxt.rename(self.tmp / "gone")
        self.eng.rename(self.tmp / "engagements/example-desk")
        self.ok("status")
        self.assertNotIn("Chasing", fde.read(self.tmp / "portfolio/queue.md"))
        self.assertFalse((nxt / "context/1-discover").exists())
        self.assertIn("example-desk", fde.read(self.tmp / "portfolio/status.md"))

    def test_reopen_archives_later_work(self):
        self.up_to("4-build")
        self.ok("reopen", self.name, "2")
        self.assertEqual(fde.current(self.eng), "2-prioritize")
        self.assertTrue((self.eng / "2-prioritize/build-order.md").is_file())
        self.assertEqual(len(list(self.eng.glob("_archive/*/3-design/SPEC.md"))), 1)
        self.ok("advance", self.name)  # the approved build order hasn't changed

    def test_factory_bridge(self):
        data, repo = self.tmp / "data", self.tmp / "digest-app"
        repo.mkdir()
        os.environ["FACTORY_DATA"] = str(data)
        self.addCleanup(os.environ.pop, "FACTORY_DATA")
        self.refuses("factory", self.name, "--repo", str(repo), because="no approved spec")
        self.up_to("4-build")
        self.refuses("factory", self.name, "--repo", str(repo), because="factory init")
        posix = re.sub(r"^([A-Za-z]):", lambda m: "/" + m[1].lower(), repo.as_posix())  # how the factory stores it
        fde.write(data / "apps/digest-app", posix + "\n")
        fde.write(data / "queue/digest-app.md", "- [x] Old item\n  - id: old\n")
        self.ok("factory", self.name, "--repo", str(repo))
        queue = fde.read(data / "queue/digest-app.md")
        self.assertIn("- [x] Old item", queue)
        self.assertEqual(queue.count("- [ ] "), 1)
        self.assertTrue((repo / "SPEC.md").is_file())
        self.ok("factory", self.name, "--repo", str(repo))
        self.assertEqual(fde.read(data / "queue/digest-app.md"), queue)
        fde.write(repo / "SPEC.md", "someone else's")
        self.refuses("factory", self.name, "--repo", str(repo), because="different SPEC.md")
        fde.write(self.eng / "7-operate/PUNCHLIST.md", "- [ ] Fix blank week\n  - id: f01\n  - Scope: a.py\n  - Done when: tests pass\n")
        self.ok("factory", self.name, "--repo", str(repo))
        self.assertIn("  - id: f01\n  - Scope: a.py", fde.read(data / "queue/digest-app.md"))

    def test_hook(self):
        f = lambda rel, text="x", agent="": {"tool_name": "Write", "agent_type": agent, "tool_input": {"file_path": str(self.tmp / rel), "content": text}}
        sh = lambda c, t="Bash": {"tool_name": t, "tool_input": {"command": c}}
        e = f"engagements/{self.name}"
        blocked = [f(f"{e}/0-intake/notes.md"), f(f"{e}/approvals.md"), f(f"{e}/context/0-intake/brief.md"), f(f"{e}/0-intake/x.xlsx"),
                   f(f"{e}/0-intake/x.md", "123-45-6789"), f(f"{e}/1-discover/x.md", agent="intake"),
                   f(f"{e}/3-design/review.md", agent="design"), f(f"{e}/3-design/SPEC.md", agent="reviewer"),
                   f(f"{e}/0-intake/brief.md", agent="orchestrator"), f("library/INDEX.md", agent="librarian"),
                   sh("rm -rf engagements"), sh("ls && rm x"), sh("Remove-Item x", "PowerShell"), sh("find . -name x -delete"),
                   sh(f"echo '| x |' >> {e}/approvals.md"), sh("curl -H \"PRIVATE-TOKEN: $GITLAB_TOKEN\" x"), sh("$env:JIRA_TOKEN", "PowerShell"),
                   sh("python gui.py"), sh("cd x && py -3 ./gui.py", "PowerShell"), sh("./gui.py"), sh("Start-Process gui.py", "PowerShell"), sh("python -m gui"), sh("cmd /c gui.py", "PowerShell"),
                   sh("python -c 'import gui; gui.main()'"),
                   f("engagements/unrouted.md", agent="intake"), {"tool_name": "mcp__slack__send_message"},
                   {"tool_name": "mcp__x__createIssue"}, {"tool_name": "mcp__snow__add-comment"}]
        allowed = [f(f"{e}/0-intake/brief.md", agent="intake"), f(f"{e}/3-design/review.md", agent="reviewer"),
                   f("library/digest.md", agent="librarian"), f(f"{e}/0-intake/brief.md"), sh("git status"), sh("python fde.py status"), sh("cat gui.py"), sh("git add fde.py gui.py test_gui.py"), sh("python -B -m unittest test_gui"),
                   sh("python fde.py status; git diff gui.py"), sh("grep -n token gui.py"), sh("cat gui-notes.md"),
                   sh(f"cat {e}/approvals.md"), sh(f"cat {e}/approvals.md; python test_fde.py 2>&1 | tail"), sh("grep -rn normal ."), {"tool_name": "mcp__drive__search_files"},
                   {"tool_name": "mcp__warehouse__execute_sql"},
                   {"tool_name": "Write", "agent_type": "build", "tool_input": {"file_path": str(Path(tempfile.gettempdir()) / "repo/a.py")}}]
        for ev in blocked:
            self.assertTrue(fde.hook_reason(ev), ev)
        for ev in allowed:
            self.assertIsNone(fde.hook_reason(ev), ev)
        broken = subprocess.run([sys.executable, str(REPO / "fde.py"), "hook"], input=b"not json", capture_output=True)
        self.assertEqual(broken.returncode, 2)

    def test_agents_match_stages(self):
        agents = {p.stem: fde.frontmatter(fde.read(p)) for p in REPO.glob(".claude/agents/*.md")}
        for stage, spec in fde.stages().items():
            self.assertEqual(spec["agent"], stage.split("-", 1)[1])
            self.assertIn(spec["agent"], agents)
        self.assertEqual(len(agents), 13)
        for name, meta in agents.items():
            self.assertEqual(meta["name"], name)
            self.assertNotIn(": ", meta["description"], f"{name}: a colon breaks YAML")


if __name__ == "__main__":
    unittest.main()
