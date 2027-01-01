"""Checks for gui.py: what it shows, what it refuses, and that its changes match the CLI. Temporary workspaces only."""
import contextlib
import html
import http.client
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import unittest
import urllib.parse
from unittest import mock

import fde
import gui
import test_fde

EXAMPLE = "example-leave-desk-digest"


class Gui(unittest.TestCase):
    def setUp(self):
        self.w = test_fde.Workspace()
        self.addCleanup(self.w.doCleanups)
        self.w.setUp()
        self.home, self.name, self.eng = self.w.tmp, self.w.name, self.w.eng
        self.server = gui.Server()
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.here = f"127.0.0.1:{self.server.server_port}"
        self.cookie = f"{self.server.cookie}={self.server.token}"

    def ask(self, method, path, body=None, **headers):
        """One request. Header values of None are left out."""
        base = {"Host": self.here, "Cookie": self.cookie}
        if method == "POST":
            base.update({"Origin": f"http://{self.here}", "Content-Type": "application/x-www-form-urlencoded"})
        base.update({k.replace("_", "-"): v for k, v in headers.items()})
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=30)
        c.putrequest(method, path, skip_host=True)
        data = urllib.parse.urlencode(body).encode() if body is not None else b""
        for k, v in {**base, **({"Content-Length": str(len(data))} if method == "POST" else {})}.items():
            if v is not None:
                c.putheader(k, v)
        c.endheaders(data)
        r = c.getresponse()
        self.code, self.got = r.status, r
        self.html = r.read().decode("utf-8", "replace")
        c.close()
        return self.html

    def get(self, path, /, code=200, **query):
        self.ask("GET", gui.url(path, **query))
        self.assertEqual(self.code, code, self.text())
        return self.html

    def send(self, page, action, code=303, which=0, **fields):
        """Fill in one of the forms on a page and send it, as a browser would."""
        found = [f for f in re.findall(r"<form .*?</form>", self.get(page), re.S) if f'action="{action}"' in f]
        self.assertTrue(found, f"no {action} form on {page}: {self.text()}")
        body = {k: html.unescape(v) for k, v in re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', found[which])}
        self.sent = {**body, **fields}
        self.ask("POST", action, self.sent)
        self.assertEqual(self.code, code, self.text())
        return self.text()

    def text(self):
        return html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(style|script).*?</\1>", "", self.html, flags=re.S)))

    def example(self):
        return shutil.copytree(test_fde.REPO / "engagements" / EXAMPLE, self.home / "engagements" / EXAMPLE)

    def files(self):
        return {p: p.read_bytes() for p in self.home.rglob("*") if p.is_file()}


class Door(Gui):
    def test_only_this_browser_on_this_address(self):
        for headers in ({"Cookie": None}, {"Cookie": f"{self.server.cookie}=wrong"}, {"Host": "evil.example"}, {"Host": "localhost:" + self.here[-5:]},
                        {"Origin": "http://evil.example"}, {"Origin": "null"}):
            for path in ("/", "/file?eng=x&path=y", "/raw?eng=x&path=y", "/nothing"):
                self.ask("GET", path, **headers)
                self.assertEqual(self.code, 403, headers)
                self.assertNotIn("Leave", self.html)

    def test_another_programs_cookie_does_not_lock_the_page(self):
        self.ask("GET", "/", Cookie='prefs={"a":1}; ' + self.cookie)
        self.assertEqual(self.code, 200)

    def test_the_opening_address_works_once(self):
        code = self.server.code
        self.ask("GET", f"/?code={code}", Cookie=None)
        self.assertEqual((self.code, self.got.getheader("Location")), (303, "/"))
        cookie = self.got.getheader("Set-Cookie")
        self.assertIn("HttpOnly; SameSite=Strict", cookie)
        self.ask("GET", "/", Cookie=cookie.split(";")[0])
        self.assertEqual(self.code, 200)
        self.ask("GET", f"/?code={code}", Cookie=None)
        self.assertEqual(self.code, 403)

    def test_listens_on_this_machine_only(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_nothing_comes_from_outside(self):
        self.get("/")
        self.assertIn("default-src 'none'", self.got.getheader("Content-Security-Policy"))
        self.assertFalse(re.findall(r"(?:src|href)=\"?(?:https?:)?//|url\(|@import", self.html))

    def test_only_listed_files_open(self):
        eng = self.example()
        fde.write(eng / "3-design/data.csv", "x")
        self.get("/file", eng=EXAMPLE, path="3-design/SPEC.md")
        for path in ("../../policies/denylist.txt", "3-design/../../../fde.py", str(self.home / "policies/denylist.txt"), "3-design/data.csv", ".gitkeep", ""):
            for route in ("/file", "/raw"):
                self.get(route, code=404, eng=EXAMPLE, path=path)
                self.assertNotIn("secret-project", self.html)
        self.get("/file", code=404, eng="../policies", path="denylist.txt")

    def test_reading_changes_nothing(self):
        self.example()
        before = self.files()
        for path in gui.GET:
            self.ask("GET", gui.url(path, name=EXAMPLE, eng=EXAMPLE, path="3-design/SPEC.md"))
        for path in gui.POST:
            self.get(path, code=404 if path not in gui.GET else 200, eng=EXAMPLE, name=EXAMPLE)
        self.assertEqual(self.files(), before)


class Rendering(unittest.TestCase):
    def test_hostile_text_does_nothing_and_stays_visible(self):
        out = gui.markdown("<script>alert(1)</script> <!-- hidden note -->\n[x](javascript:alert(1))\n[y](javascript:go)\n![i](http://evil/i.png)\n"
                           "[ok](https://a.example/?a=1&b=\"onmouseover=x)\na\u202eb\u200bc\0")
        self.assertNotRegex(out, r"<script|<img|href=\"javascript|<!--|\"onmouseover")
        for seen in ("&lt;script&gt;alert(1)", "&lt;!-- hidden note --&gt;", "(javascript:go)", "http://evil/i.png", "[U+202E]", "[U+200B]", "[U+0000]"):
            self.assertIn(seen, out)
        self.assertIn('href="https://a.example/', out)
        self.assertIn('<a href="http://t.example/7" target="_blank" rel="noopener noreferrer">http://t.example/7</a>.', gui.inline("reply: http://t.example/7."))
        self.assertEqual(gui.inline("http://x/**a** `http://y`").count("<a "), 1)

    def test_nothing_in_a_file_goes_missing(self):
        self.assertIn("delete all records", gui.markdown("hi\n\n| We will delete all records |\n|---|\n\nbye"))
        self.assertIn("alone", gui.markdown("| alone |\n|---|"))
        for c in "\ufe01\U000e0101\u034f\u3164\u115f\u2800\u2028":
            self.assertIn(f"[U+{ord(c):04X}]", gui.markdown(f"a{c}b"))
        start = time.time()
        gui.markdown("**a " * 20000)
        self.assertLess(time.time() - start, 5)

    def test_formats(self):
        out = gui.markdown("---\nto: lead\n---\n# Title\ntext **bold `co**de`** end\nnext line\n\n- [ ] open\n  - [x] shut\n1. one\n\n| A | B |\n|---|---|\n| 1 | **2** |\n\n```hidden words\n<b>\n```\n~~odd~~\n```\nnever closed")
        for seen in ('<pre class="front">---\nto: lead\n---</pre>', "<h3>Title</h3>", "<strong>bold <code>co**de</code></strong>", '<li class="in0">☐ open',
                     '<li class="in1">☑ done: shut', "1. one", "<td><strong>2</strong></td>", "hidden words", "<pre>&lt;b&gt;</pre>", "~~odd~~", "never closed"):
            self.assertIn(seen, out)


class Reading(Gui):
    def test_today_matches_decisions_needed(self):
        eng = self.example()
        fde.write(self.eng / "0-intake/questions.md", "- [ ] Who is the sponsor?\n")
        fde.write(eng / "7-operate/questions.md", "- [ ] Who owns `this`?\n")
        fde.write(self.home / "engagements/unrouted.md", "# Tickets\n\n- [ ] jira:HR-5 (Task) http://x/HR-5\n- [ ] pull: jira is down\n")
        fde.write(self.home / "public/story.md", "Prep fell by 40%")
        self.w.ok("status")
        self.get("/")
        shown = " ".join(self.text().split())
        daily = fde.read(self.home / "portfolio/decisions-needed.md")
        lines = re.findall(r"^- \[ \] \*\*.*?\*\*(?: \([\w-]+\))?:? ?(.+)", daily, re.M)
        self.assertEqual(len(lines), 11)
        for line in lines:
            core = re.sub(r": `python fde.py approve.*?`|^blocked: |`|\. Choose where it goes.*", "", line)
            core = re.sub(r"^answer: |^Open support: ", "", core)
            self.assertIn(" ".join(core.split()), shown)
        real, fictional = self.text().split("Fictional exercises")
        self.assertIn("Who is the sponsor?", real)
        self.assertNotIn("benefits lead", real)
        self.assertIn("benefits lead", fictional)

    def test_today_says_when_nothing_waits(self):
        self.get("/")
        self.assertIn("Nothing is waiting on you.", self.text())

    def test_engagement_shows_stages_needs_and_files(self):
        self.example()
        self.get("/engagement", name=self.name)
        self.assertIn("brief.md is missing", self.text())
        self.assertIn('class="now" aria-current="step"', self.html)
        self.get("/engagement", name=EXAMPLE)
        self.assertIn("6-adopt/playbooks/first-digest-with-a.md", self.text())
        self.get("/file", eng=EXAMPLE, path="3-design/SPEC.md", source=1)
        self.assertIn("candidate: Stop building the Monday digest by hand", self.text())
        self.get("/engagement", code=404, name="nobody")


class Deciding(Gui):
    def order(self):
        self.w.up_to("2-prioritize")
        self.w.order("| 1 | Digest | 5 | 4 | 4 | 4 | 2 | 15 |", "| 2 | Chasing | 3 | 4 | 3 | 3 | 2 | 11 |")
        self.review = gui.url("/review", eng=self.name, item="2-prioritize")

    def test_approving_a_build_order_writes_what_the_cli_writes(self):
        self.order()
        self.send(self.review, "/approve", said="yes | go\nahead")
        mine = fde.read(self.eng / "approvals.md")
        (self.eng / "approvals.md").rename(self.home / "mine.md")
        self.w.ok("approve", self.name, "2", "--said", "yes | go\nahead")
        strip = lambda t: re.sub(r"\d\d:\d\d", "", t)
        self.assertEqual(strip(mine), strip(fde.read(self.eng / "approvals.md")))
        self.assertEqual(fde.current(self.eng), "2-prioritize")

    def test_refusals_record_nothing(self):
        self.order()
        before = self.files()
        self.assertIn("own words", self.send(self.review, "/approve", 409, said="  "))
        self.get(self.review)
        good = {**self.sent, "said": "yes"}
        for headers in ({"Cookie": None}, {"Cookie": f"{self.server.cookie}=x"}, {"Host": "evil.example"}, {"Origin": "http://evil.example"}, {"Origin": "null"}, {"Origin": None}):
            self.ask("POST", "/approve", good, **headers)
            self.assertEqual(self.code, 403, headers)
        self.ask("GET", gui.url("/approve", **good))
        self.assertEqual(self.code, 404)
        self.assertEqual(self.files(), before)

    def test_a_form_works_once(self):
        self.order()
        self.send(self.review, "/approve", said="yes")
        self.ask("POST", "/approve", self.sent)
        self.assertEqual(self.code, 409)
        self.assertEqual(fde.read(self.eng / "approvals.md").count("| yes |"), 1)

    def test_content_changed_after_display_is_refused_and_shown_again(self):
        self.order()
        p = self.eng / "2-prioritize/build-order.md"
        real, sneak = gui.Handler.change, lambda h: (fde.write(p, fde.read(p) + "\nsneaky line\n"), real(h))
        gui.Handler.change = sneak
        self.addCleanup(setattr, gui.Handler, "change", real)
        out = self.send(self.review, "/approve", 409, said="yes, my reason")
        self.assertIn("changed since", out)
        self.assertIn("sneaky line", out)
        self.assertIn("You wrote: yes, my reason", out)
        self.assertRegex(self.html, r'name="said" required></textarea>')
        self.assertFalse((self.eng / "approvals.md").exists())

    def test_seen_is_checked_for_every_kind_when_given(self):
        self.order()
        self.w.refuses("approve", self.name, "2", "--said", "yes", "--seen", "old", because="changed since you saw it")
        digest = fde.gate_digest(self.eng / "2-prioritize", fde.stages()["2-prioritize"])
        self.w.ok("approve", self.name, "2", "--said", "yes", "--seen", digest)

    def test_spec_and_release_show_what_is_needed(self):
        self.w.up_to("3-design")
        for f in ("DECISIONS.md", "PUNCHLIST.md"):
            self.w.output("3-design", f)
        self.w.output("3-design", "SPEC.md", candidate="Digest", hosting="hub")
        review = gui.url("/review", eng=self.name, item="3-design")
        self.get(review)
        self.assertNotIn('action="/approve"', self.html)
        self.assertIn("review.md is missing", self.text())
        self.w.review("3-design")
        self.get(review)
        for f in ("SPEC.md", "DECISIONS.md", "PUNCHLIST.md", "review.md"):
            self.assertIn(f"3-design/{f}</h2>", self.html)
        self.send(review, "/approve", said="build it")
        self.w.ok("advance", self.name)
        self.w.finish("4-build")
        self.w.output("5-deploy", "release-notes.md", target="hub"), self.w.output("5-deploy", "runbook.md")
        release = gui.url("/review", eng=self.name, item="5-deploy")
        self.get(release)
        reviewed = fde.frontmatter(fde.read(self.eng / "context/4-build/review.md"))["reviewed"]
        for seen in ("Approve release", reviewed, "in this folder", "hub"):
            self.assertIn(seen, self.text())
        self.send(release, "/approve", said="ship")
        self.w.output("5-deploy", "verification.md", verdict="pass", release=fde.gate_digest(self.eng / "5-deploy", fde.stages()["5-deploy"]))
        self.w.ok("advance", self.name)

    def test_answer_ticks_the_question_and_keeps_reply_links(self):
        q = self.eng / "0-intake/questions.md"
        fde.write(q, "- [ ] Which system?\n  - reply 2026-12-03: http://x/1\n- [ ] Who?\n")
        self.send("/", "/answer", said="The case\nsystem")
        self.assertRegex(fde.read(q), r"^- \[x\] Which system\?\n  - answer \d{4}-\d\d-\d\d: The case system\n  - reply 2026-12-03: http://x/1\n- \[ \] Who\?\n$")
        self.assertNotIn("Which system?", fde.read(self.home / "portfolio/decisions-needed.md"))
        self.w.refuses("answer", self.name, "0", "Which system?", "--said", "x", because="no longer open")
        self.w.refuses("answer", self.name, "0", "Who?", "--said", " ", because="needs Nick's answer")
        self.assertIn("contains a SSN", self.send("/", "/answer", 409, said="123-45-6789"))
        self.w.ok("answer", self.name, "0", "Who?", "--said", "the lead")
        self.assertEqual(fde.questions(self.eng / "0-intake"), [])

    def test_long_question_is_shown_whole_and_answered_after_it(self):
        q = self.eng / "0-intake/questions.md"
        fde.write(q, "- [ ] May we use the ex\u00adport?\n  - reply 2026-12-03: http://x/1\n  It includes salary data.\n\nend\n")
        self.assertIn("It includes salary data.", (self.get("/"), self.text())[1])
        self.send("/", "/answer", said="No")
        self.assertRegex(fde.read(q), r"^- \[x\] May we use the ex\u00adport\?\n  It includes salary data\.\n  - answer [\d-]+: No\n  - reply 2026-12-03: http://x/1\n\nend\n$")

    def test_change_request_blocks_approval_until_ticked(self):
        self.order()
        self.send(self.review, "/changes", said="Pain is\ntoo high")
        path = self.eng / "2-prioritize/changes.md"
        self.assertRegex(fde.read(path), r"\n- \[ \] \d{4}-\d\d-\d\d `build-order.md`: Pain is too high\n$")
        self.w.refuses("advance", self.name, because="fix: changes.md: ")
        self.w.refuses("approve", self.name, "2", "--said", "yes", because="Pain is too high")
        self.get(self.review)
        self.assertNotIn('action="/approve"', self.html)
        self.send(self.review, "/changes", said="And another")
        self.assertEqual(len(fde.changes(path.parent)), 2)
        fde.write(path, fde.read(path).replace("- [ ]", "- [x]") + "  - Lowered pain to 3\n")
        self.get(self.review)
        self.assertIn("Lowered pain to 3", self.text())
        self.send(self.review, "/approve", said="yes")
        self.assertIsNone(fde.hook_reason({"tool_name": "Edit", "agent_type": "prioritize", "tool_input": {"file_path": str(path), "new_string": "x"}}))

    def message(self, name="invite.md", ticket="", text="hello"):
        head = f"ticket: {ticket}" if ticket else "to: team\nchannel: email\nsubject: invite\nattachments: playbooks/guide.md"
        fde.write(self.eng / "6-adopt/outbox" / name, f"---\n{head}\n---\n{text}\n")
        return gui.url("/review", eng=self.name, item=f"6-adopt/outbox/{name}")

    def test_messages_with_attachments_and_change_requests(self):
        self.w.up_to("6-adopt")
        self.w.output("6-adopt", "enablement-plan.md")
        fde.write(self.eng / "6-adopt/playbooks/guide.md", "How to do it")
        review = self.message()
        self.get("/")
        self.assertIn("6-adopt/outbox/invite.md", self.text())
        self.get(review)
        self.assertIn("How to do it", self.text())
        self.assertIn("Approve; I'll send it myself", self.text())
        self.send(review, "/changes", said="Warmer")
        self.w.refuses("approve", self.name, "6-adopt/outbox/invite.md", "--said", "ok", because="open change request")
        self.get(review)
        self.assertNotIn('action="/approve"', self.html)
        self.get("/")
        self.assertNotIn("Approve sending", self.text())
        log = self.eng / "6-adopt/changes.md"
        fde.write(log, fde.read(log).replace("- [ ]", "- [x]"))
        self.send(review, "/approve", said="ok")
        self.w.ok("advance", self.name)
        self.message(text="see http")
        fde.write(self.eng / "6-adopt/outbox/invite.md", "---\nto: team\nchannel: email\nsubject: x\nattachments: ../../../policies/denylist.txt\n---\nhi")
        self.get(review)
        self.assertIn("missing or invalid attachment", self.text())
        self.assertNotIn("secret-project", self.html)
        self.assertNotIn('action="/approve"', self.html)

    def test_ticket_comment_is_posted_once_and_never_retried(self):
        server = self.w.tickets("| gitlab:hr/app | leave-desk-first |\n")
        server.issues = {"gitlab:hr/app#7": []}
        self.w.ok("pull")
        fde.write(self.eng / "0-intake/outbox/reply.md", "---\nticket: gitlab:hr/app#7\n---\nWhich export?\n")
        review = gui.url("/review", eng=self.name, item="0-intake/outbox/reply.md")
        self.get(review)
        self.assertIn("Approve and post to gitlab:hr/app#7", self.text())
        self.send(review, "/changes", said="Say please")
        log = self.eng / "0-intake/changes.md"
        fde.write(log, fde.read(log).replace("- [ ]", "- [x]"))
        self.w.output("0-intake", "brief.md", team="Leave Desk", sensitivity="internal")
        self.assertEqual(fde.extra_rules(self.eng, "0-intake", self.eng / "0-intake"), [])
        call = fde.call
        fde.call = lambda *a, **k: {}
        self.addCleanup(setattr, fde, "call", call)
        self.assertIn("not confirmed as posted", self.send(review, "/approve", 409, said="yes"))
        self.assertFalse((self.eng / "approvals.md").exists())
        fde.call = call
        self.ask("POST", "/approve", self.sent)
        self.assertEqual((self.code, server.issues["gitlab:hr/app#7"]), (409, []))
        self.send(review, "/approve", said="yes")
        self.assertEqual([b for _, b in server.issues["gitlab:hr/app#7"]], ["Which export?"])
        self.assertEqual(fde.outbox(self.eng, self.eng / "0-intake"), [])

    def test_support_row_update_goes_to_the_operate_agent(self):
        eng = self.example()
        self.send("/", "/changes", said="Ask again")
        self.assertIn('`support-log.md`: "Monday was a holiday', fde.read(eng / "7-operate/changes.md"))
        self.w.ok("check", EXAMPLE)
        self.assertIn("also fix: 7-operate/changes.md", self.w.out.getvalue())

    def test_closed_stage_cannot_get_requests(self):
        self.order()
        self.get(self.review)
        self.send(self.review, "/approve", said="ok")
        self.get(self.review)
        fields = dict(eng=self.name, stage="1-discover", file="baseline.md", said="x", shown="", key="k1", back="/")
        self.ask("POST", "/changes", fields)
        self.assertEqual(self.code, 409)
        self.assertIn("current stage's approval files", self.text())

    def test_public_draft(self):
        draft = self.home / "public/story.md"
        fde.write(draft, "Prep fell by 40% <script>x</script>")
        review = gui.url("/review", eng="public", item="story.md")
        self.get(review)
        self.assertNotIn('action="/approve"', self.html)
        fde.write(self.home / "public/reviews/story.md", test_fde.fill(fde.read(self.home / "public/templates/review.md"), verdict="pass", reviewed=fde.fingerprint([draft])))
        self.get(review)
        self.assertIn("line 1: 40%", self.text())
        self.assertNotIn("<script>x", self.html)
        self.send(review, "/approve", said="publish")
        self.assertIn("story.md | publish |", fde.read(self.home / "public/approvals.md"))


class Moving(Gui):
    def test_new_engagement_then_extract(self):
        self.send("/new", "/new", team="Team Two", short="")
        self.assertIn("/extract?eng=team-two-first", self.got.getheader("Location"))
        eng = self.home / "engagements/team-two-first"
        path, form = eng / "0-intake/extract.md", gui.url("/extract", eng="team-two-first", team="Team Two")
        self.w.ok("new-engagement", "Team Three")
        tree = lambda e: {p.relative_to(e).as_posix(): p.read_bytes() for p in e.rglob("*") if p.is_file()}
        self.assertEqual(tree(eng), tree(self.home / "engagements/team-three-first"))
        full = dict(team="Team Two", sponsor="Team lead", task="Count <b>\nby hand", wrong="It is slow", date0="2026-12-01", count0="60 | cases", source0="lead's log")
        self.assertNotRegex(self.get(form), r'name="reviewed"[^>]*checked')
        self.assertIn("contains a secret", self.send(form, "/extract", 409, **{**full, "wrong": "ghp_" + "a" * 30, "reviewed": "yes"}))
        self.assertIn("Count &lt;b&gt;", self.html)  # what was typed is still there to correct
        self.assertIn("contains a SSN", self.send(form, "/extract", 409, **{**full, "task": "123-45-6789"}))
        self.assertIn("each count needs", self.send(form, "/extract", 409, **{**full, "source0": ""}))
        self.assertIn("before marking it reviewed", self.send(form, "/extract", 409, **{**full, "task": "", "reviewed": "yes"}))
        self.assertFalse(path.exists())
        self.send(form, "/extract", **full, reviewed="yes")
        self.assertEqual(fde.frontmatter(fde.read(path)), {"reviewed": "yes"})
        self.assertIn("| 2026-12-01 | 60 / cases | lead's log |", fde.read(path))
        self.get(form)
        self.assertNotRegex(self.html, r'name="reviewed"[^>]*checked')
        self.assertIn('value="60 / cases"', self.html)
        self.send(form, "/extract", **full)  # an edit without the tick
        self.assertEqual(fde.frontmatter(fde.read(path)), {"reviewed": "no"})

    def test_extract_written_another_way_is_kept_whole_and_closes_with_intake(self):
        path, form = self.eng / "0-intake/extract.md", gui.url("/extract", eng=self.name)
        self.assertIn("Reviewed fixture</textarea>", self.get(form))
        self.send(form, "/extract", text="Edited", reviewed="yes")
        self.assertEqual(fde.read(path), "---\nreviewed: yes\n---\nEdited\n")
        self.get(form)
        fields = dict(self.sent, key="again", text="late")
        fde.write(path, "---\nreviewed: yes\n---\nEdited elsewhere\n")
        self.ask("POST", "/extract", fields)
        self.assertIn("changed since", self.text())
        self.assertIn("You wrote: late", self.text())
        self.assertIn("Edited elsewhere</textarea>", self.html)
        self.w.finish("0-intake")
        self.get(form)
        self.assertNotIn("<form", self.html.split("<main")[1])
        self.ask("POST", "/extract", {**fields, "key": "more"})
        self.assertIn("read only", self.text())

    def test_extract_keeps_what_the_form_does_not_know(self):
        path, form = self.eng / "0-intake/extract.md", gui.url("/extract", eng=self.name)
        fde.write(path, "---\nsource: workshop\nreviewed: yes\n---\nCo\u00adordination\n")
        self.assertIn("source: workshop", self.get(form))
        text = html.unescape(re.search(r'name="text"[^>]*>(.*?)</textarea>', self.html, re.S)[1])
        self.send(form, "/extract", text=text, reviewed="yes")
        self.assertEqual(fde.read(path), "---\nreviewed: yes\nsource: workshop\n---\nCo\u00adordination\n")
        path.rename(self.home / "old.md")
        many = {f"{k}{i}": v for i in range(90) for k, v in (("date", "2026-12-01"), ("count", str(i)), ("source", "log"))}
        self.send(form, "/extract", team="T", sponsor="S", task="T", wrong="W", **many)
        self.assertEqual(fde.read(path).count("| log |"), 90)
        self.ask("POST", "/extract", {**self.sent, "key": "stale", "count0": "typed count"})
        self.assertIn("2026-12-01 | typed count | log", self.text())

    def test_advance_only_when_ready_and_only_one_stage(self):
        page = gui.url("/engagement", name=self.name)
        self.assertNotIn('action="/advance"', self.get(page))
        self.w.output("0-intake", "brief.md", team="Leave Desk", sensitivity="internal")
        self.send(page, "/advance")
        self.assertEqual(fde.current(self.eng), "1-discover")
        self.ask("POST", "/advance", {**self.sent, "key": "second click"})
        self.assertIn("now at 1-discover", self.text())
        self.ask("POST", "/advance", {**self.sent, "key": "third", "stage": "1-discover"})
        self.assertIn("baseline.md is missing", self.text())
        (self.home / ".fde-transition").mkdir()
        self.w.output("1-discover", "baseline.md", candidate="Digest", outcome="Backlog"), self.w.output("1-discover", "pain-map.md")
        self.assertIn("another transition is running", self.send(page, "/advance", 409))
        self.assertIn("This page never removes it", self.text())
        self.assertTrue((self.home / ".fde-transition").is_dir())

    def test_queue_allocates_and_starts_discovery(self):
        self.w.up_to("2-prioritize")
        self.w.order("| 1 | Digest | 5 | 4 | 4 | 4 | 2 | 15 |", "| 2 | Chasing | 3 | 4 | 3 | 3 | 2 | 11 |")
        self.w.ok("approve", self.name, "2", "--said", "ok"), self.w.ok("advance", self.name)
        self.assertEqual(fde.current(self.eng), "queued")
        self.assertIn("Discovery in use0 of 1 (none)", (self.get("/queue"), self.text())[1])
        self.assertIn("record Nick's decision", self.send("/queue", "/start", 409, route="build", said=""))
        self.assertIn("record Nick's decision", self.send("/queue", "/start", 409, route="", said="go"))
        self.assertFalse((self.eng / "selection.md").exists())
        self.send("/queue", "/new", short="chasing")
        self.assertTrue((self.home / "engagements/leave-desk-chasing/0-intake/focus.md").is_file())
        self.assertIn('name="team" value="Leave Desk"', self.get("/extract", eng="leave-desk-chasing"))
        self.send("/queue", "/start", route="simplify", said="Rules first")
        mine = fde.read(self.eng / "selection.md")
        (self.eng / "selection.md").rename(self.home / "mine.md")
        self.w.ok("start", self.name, "--candidate", "Digest", "--route", "simplify", "--said", "Rules first")
        self.assertEqual(mine, fde.read(self.eng / "selection.md"))

    def test_refresh(self):
        (self.home / "portfolio/status.md").rename(self.home / "old.md")
        self.send("/", "/refresh")
        self.assertTrue((self.home / "portfolio/status.md").is_file())


class Records(Gui):
    def setUp(self):
        super().setUp()
        self.page = gui.url("/engagement", name=self.name)

    def test_closing_a_follow_up_keeps_its_wording(self):
        path = self.eng / "commitments.md"
        start = fde.COMMITMENTS + "| Check `it` | Lead | 2027-01-02 | |\n|  Other |Nick| Later |  |\n"
        fde.write(path, start)
        self.assertIn("needs evidence", self.send("/", "/close", 409, evidence=" "))
        self.assertEqual(fde.read(path), start)
        self.send("/", "/close", evidence="seen | in\nnotes.md")
        today = f"{gui.datetime.now():%Y-%m-%d}"
        self.assertEqual(fde.read(path), start.replace("2027-01-02 | |", f"2027-01-02 | {today}: seen / in notes.md |"))
        self.send(self.page, "/close", evidence="done")
        self.assertIn(f"|  Other |Nick| Later | {today}: done |", fde.read(path))
        self.assertEqual(fde.followups(self.eng), [])
        self.w.refuses("close", self.name, "Other", "--evidence", "x", because="no longer open")
        fde.write(path, "| Action | Owner | Due or trigger | Evidence | Note |\n|---|---|---|---|---|\n| A | B | C | | x |\n")
        self.w.refuses("close", self.name, "A", "--evidence", "x", because="must be the last column")
        fde.write(path, fde.COMMITMENTS + "| A | B | C | |\n| A | D | E | |\n")
        self.w.refuses("close", self.name, "A", "--evidence", "x", because="same wording")

    def test_effort_adds_then_corrects_one_row_per_day(self):
        path = self.eng / "effort.md"
        self.assertNotRegex(self.get(self.page), r'name="minutes" value="\d')
        self.send(self.page, "/effort", date="2026-12-01", minutes="30", interventions="2", waiting="0")
        self.send(self.page, "/effort", date="2026-12-02", minutes="5", interventions="0", waiting="1")
        out = self.send(self.page, "/effort", 409, date="2026-12-01", minutes="99", interventions="9", waiting="9")
        self.assertIn("already logged", out)
        self.assertIn('name="minutes" value="30"', self.html)
        self.send(gui.url("/engagement", name=self.name, day="2026-12-01"), "/effort", date="2026-12-01", minutes="45", interventions="2", waiting="0")
        self.assertEqual(fde.read(path), fde.EFFORT + "| 2026-12-01 | 45 | 2 | 0 |\n| 2026-12-02 | 5 | 0 | 1 |\n")
        for bad in (dict(minutes="1.5"), dict(minutes="-1"), dict(waiting=""), dict(date="2999-01-01"), dict(date="2026-1-2"), dict(date="soon")):
            self.send(self.page, "/effort", 409, **{**dict(date="2026-12-03", minutes="1", interventions="1", waiting="1"), **bad})
        self.assertEqual(len(fde.effort_days(self.eng)), 2)
        self.w.ok("effort", self.name, "2026-12-02", "--minutes", "6", "--interventions", "0", "--waiting", "1")
        self.assertEqual(fde.performance(self.eng)[1:4], [51, 2, 1])
        path.rename(self.home / "effort.md")
        self.w.ok("effort", self.name, "2026-12-02", "--minutes", "6", "--interventions", "0", "--waiting", "1")
        self.assertEqual(fde.read(path), fde.EFFORT + "| 2026-12-02 | 6 | 0 | 1 |\n")


class Results(Gui):
    LOG = "# Approvals\n\n| Date | Item | Nick said | Fingerprint |\n|---|---|---|---|\n"

    def fixture(self):
        """Hand-checked: one measured engagement, one with nothing, and the example."""
        self.example()
        self.w.finish("0-intake")
        order = self.eng / "2-prioritize/build-order.md"
        fde.write(order, "ranking")
        good = fde.fingerprint([order])
        fde.write(self.eng / "approvals.md", self.LOG + f"| Simulation | 3-design | fixture | x |\n| 2026-12-07 09:00 | 2-prioritize | first try | stale |\n| 2026-12-08 09:00 | 2-prioritize | go <b> | {good} |\n")
        fde.write(self.eng / "_archive/20261209-reopen-2/selection.md", "---\ncandidate: Digest\nroute: build\ndate: 2026-12-08\n---\nBuild it\n")
        fde.write(self.eng / "selection.md", "---\ncandidate: Digest\nroute: enable\ndate: 2026-12-14\n---\nTrain instead\n")
        self.w.output("1-discover", "baseline.md", outcome="Backlog", outcome_before="40 cases", time_spent="3 hours", volume="60", error_rate="3 of 8")
        self.w.output("8-measure", "impact.md", outcome="Backlog", outcome_after="unmeasured", hours_returned="6", team_owned="yes", time_spent="1 hour", volume="61", error_rate="unmeasured", measured_on="2026-12-13")
        for a, b in (("1-discover", "baseline.md"), ("8-measure", "impact.md")):
            fde.write(self.eng / "context" / a / b, fde.read(self.eng / a / b))
        fde.write(self.eng / "effort.md", fde.EFFORT + "| 2026-12-07 | 100 | 2 | 1 |\n| 2026-12-13 | 80 | 1 | 0 |\n| 2026-12-14 | 500 | 5 | 5 |\n")
        fde.write(self.eng / "commitments.md", fde.COMMITMENTS + "| In week | Lead | x | 2026-12-10: seen |\n| Undated proof | Lead | x | a note |\n| Late one | Lead | 2026-01-05 | |\n"
                  "| Next one | Nick | 2999-01-05 | |\n| Some day | Nick | After launch | |\n")
        self.w.ok("new-engagement", "Team Two")

    def test_decisions(self):
        self.fixture()
        rows = [(d["date"], d["kind"], d["item"], d["said"], d["note"]) for d in gui.decisions(self.name)]
        self.assertEqual(rows, [
            ("2026-12-14", "Allocated", "enable: Digest", "Train instead", "Counts"),
            ("2026-12-08 09:00", "Approved", "2-prioritize", "go <b>", "Counts"),
            ("2026-12-08", "Allocated", "build: Digest", "Build it", "Archived when the stage was reopened"),
            ("2026-12-07 09:00", "Approved", "2-prioritize", "first try", "File changed since, so it no longer counts"),
            ("Simulation", "Approved", "3-design", "fixture", "File changed since, so it no longer counts")])
        everything = [d["date"] for d in gui.decisions()]
        self.assertEqual(everything.index("Simulation"), next(i for i, d in enumerate(everything) if not gui.real_date(d)))
        self.assertNotIn(EXAMPLE + "</td>", self.get("/decisions", eng=self.name))
        self.assertIn("go &lt;b&gt;", self.html)

    def test_impact(self):
        self.fixture()
        self.assertEqual(gui.impact_of(self.eng), dict(
            name=self.name, outcome="Backlog", before="40 cases", after="unmeasured", measures=[("Time", "3 hours", "1 hour"), ("Volume", "60", "61"), ("Errors", "3 of 8", "unmeasured")],
            hours="6", minutes=680, ratio="0.53", owned="yes", measured_on="2026-12-13", done=True))
        self.get("/impact")
        real, examples = self.text().split("Fictional exercises")
        self.assertIn("Hours returned6, from 1 of 2 engagements", real)
        self.assertIn("My logged hours11.3, from 1 of 2 engagements", real)
        self.assertIn("1/1 (100%)", real)
        two = real[real.index("team-two-first"):]
        self.assertEqual((two.count("unmeasured"), "not logged" in two, "not measured" in two), (11, True, True))
        self.assertIn("20 min average", examples)
        self.get("/file", eng=self.name, path="context/8-measure/impact.md")
        self.assertIn("What else could explain this", self.text())

    def test_week(self):
        self.fixture()
        self.get("/week", of="2026-12-09")
        text = html.unescape(re.search(r"readonly>(.*?)</textarea>", self.html, re.S)[1])
        dated, now = text.split("\nAs of ")
        self.assertEqual(dated, """FDE week 2026-12-07 to 2026-12-13
Internal. Not cleared for public use.

Decisions and allocations
- 2026-12-07 leave-desk-first: approved 2-prioritize. "first try"
- 2026-12-08 leave-desk-first: allocated build: Digest. "Build it"
- 2026-12-08 leave-desk-first: approved 2-prioritize. "go <b>"

Follow-ups closed
- leave-desk-first: In week. 2026-12-10: seen

Results measured
- leave-desk-first, 2026-12-13: Backlog: 40 cases; now unmeasured. Hours returned: 6. Team can maintain it: yes

My time
- 180 minutes, 3 interventions, 1 waiting days, over 2 logged days
""")
        self.assertIn("Overdue\n- leave-desk-first: Late one (Lead, 2026-01-05)\n\nDue next\n- leave-desk-first: Next one (Nick, 2999-01-05)\n1 open follow-up(s) without a date", now)
        self.assertIn("team-two-first (0-intake): not started", now)
        self.assertNotIn("example-", text)
        self.assertIn("None recorded.", gui.week_text(gui.datetime(2020, 1, 1).date()))


FAKE = """import json, os, subprocess, sys, time
say = lambda **e: print(json.dumps(e), flush=True)
mode, box = os.environ["FAKE_MODE"], os.environ["FAKE_BOX"]
json.dump(sys.argv[1:], open(os.path.join(box, "args.json"), "w"))
print("plain <b>line</b>", flush=True)
say(type="assistant", message={"content": ["odd shape"]})
say(type="assistant", message={"content": [{"type": "text", "text": "Looking"}, {"type": "tool_use", "name": "Bash", "input": {"command": "python fde.py check x"}}]})
if mode == "slow":
    child = "import time, pathlib, sys\\nwhile True: pathlib.Path(sys.argv[1]).write_text(str(time.time())); time.sleep(.05)"
    subprocess.Popen([sys.executable, "-c", child, os.path.join(box, "beat")])
    time.sleep(60)
if mode == "fail":
    say(type="result", is_error=True, result="Not logged in. Please run /login")
    sys.exit(1)
if mode == "crash":
    print("Traceback: boom", flush=True)
    sys.exit(3)
print("Ignoring 10 entries: this workspace has not been trusted.", flush=True)
say(type="system", subtype="permission_denied", message="raw system note")
say(type="user", message={"content": [{"type": "tool_result", "is_error": True, "content": "This command requires approval"}]})
say(type="result", is_error=False, result="All **done**\\n\\n| Who | Due |\\n|---|---|\\n| Lead | May |")
"""


class Agents(Gui):
    def setUp(self):
        super().setUp()
        gui.AGENTS.run = None
        self.box = self.home / "box"
        fde.write(self.box / "fake.py", FAKE)
        if os.name == "nt":
            claude = self.box / "claude.cmd"
            fde.write(claude, f'@"{sys.executable}" "%~dp0fake.py" %*\n')
        else:
            claude = self.box / "claude"
            fde.write(claude, f'#!/bin/sh\nexec "{sys.executable}" "{self.box}/fake.py" "$@"\n')
            claude.chmod(0o755)
        for patch in (mock.patch.object(fde.shutil, "which", lambda name: str(claude)), mock.patch.dict(os.environ, FAKE_BOX=str(self.box), FAKE_MODE="")):
            patch.start(), self.addCleanup(patch.stop)
        self.addCleanup(lambda: gui.AGENTS.run and gui.AGENTS.run.stop())
        self.page = gui.url("/engagement", name=self.name)

    def start(self, mode):
        os.environ["FAKE_MODE"] = mode
        self.send(self.page, "/run")
        self.assertEqual(self.got.getheader("Location"), "/run")

    def until(self, what):
        for _ in range(200):
            if what():
                return
            time.sleep(0.05)
        self.fail("timed out")

    def test_progress_block_and_stop(self):
        self.start("slow")
        run, beat = gui.AGENTS.run, self.box / "beat"
        self.until(beat.exists), self.until(lambda: len(run.lines) == 4)
        live = json.loads(self.get("/live", **{"from": 2}))
        self.assertEqual((live["ended"], live["lines"], live["count"]), (False, ["Looking", "Bash: python fde.py check x"], 4))
        self.assertIn("plain &lt;b&gt;line", self.get("/run"))
        self.assertIn("The agents are working on", self.get("/"))
        self.assertIn("agents are working", self.send(self.page, "/effort", 409, date="2026-12-01", minutes="1", interventions="1", waiting="1"))
        self.assertEqual(fde.effort_days(self.eng), [])
        self.w.ok("new-engagement", "Team Two")
        self.send(gui.url("/engagement", name="team-two-first"), "/effort", date="2026-12-01", minutes="1", interventions="1", waiting="1")
        self.assertIn("One run at a time", self.send_run("team-two-first"))
        self.assertIs(gui.AGENTS.run, run)
        self.send("/run", "/stop")
        self.assertFalse(run.active)
        time.sleep(0.3)
        last = beat.read_text()
        time.sleep(0.4)
        self.assertEqual(beat.read_text(), last, "a child is still running")
        self.assertIn("You stopped the run", self.get("/run"))
        args = json.loads(fde.read(self.box / "args.json"))
        self.assertEqual(args[:5], ["-p", "--agent", "orchestrator", "--permission-mode", "acceptEdits"])
        self.assertEqual(args[-1], f"advance {self.name}")
        self.assertNotIn(self.server.token, str(args) + str(os.environ))

    def send_run(self, name):
        self.ask("POST", "/run", {"eng": name, "key": "other", "back": "/"})
        self.assertEqual(self.code, 409)
        return self.text()

    def test_failures_say_what_to_do(self):
        self.start("fail")
        self.until(lambda: not gui.AGENTS.run.active)
        self.get("/run")
        for seen in ("Failed", "Not logged in", "claude auth login"):
            self.assertIn(seen, self.text())
        self.start("crash")
        self.until(lambda: not gui.AGENTS.run.active)
        self.get("/run")
        self.assertIn("Traceback: boom", self.text())
        with mock.patch.object(fde.shutil, "which", lambda name: None):
            self.assertIn("claude command wasn't found", self.send(self.page, "/run", 409))

    def test_a_run_that_ends_says_how(self):
        fde.write(self.eng / "0-intake/questions.md", "- [ ] Who is the sponsor?\n")
        before = self.files()
        self.start("done")
        self.until(lambda: not gui.AGENTS.run.active)
        self.get("/run")
        for seen in ("Waiting on you", "All done", "Who is the sponsor?", "refused or failed: This command requires approval",
                     "Still open for the agents: brief.md is missing", "accept the trust prompt"):
            self.assertIn(seen, self.text())
        self.assertNotIn("raw system note", self.text())
        self.assertIn("<strong>done</strong>", self.get("/run"))
        self.assertIn("<table", self.get("/run"))
        after = self.files()
        self.assertEqual({p for p in after if after[p] != before.get(p)}, {self.box / "args.json"})  # no transcript
        fde.write(self.eng / "0-intake/questions.md", "")
        self.assertIn("Ended with work left", (self.get("/run"), self.text())[1])
        (self.home / ".fde-transition").mkdir()
        self.get("/")
        self.assertIn("leftover", self.text())

    def test_starts_on_a_clean_checkout(self):
        """The real command in a fresh folder, with only the standard library and a browser that is a script."""
        root = self.home / "checkout"
        for f in ("fde.py", "gui.py"):
            fde.write(root / f, fde.read(test_fde.REPO / f))
        shutil.copytree(test_fde.REPO / "stages", root / "stages"), shutil.copytree(test_fde.REPO / "policies", root / "policies", ignore=lambda *_: ["denylist.txt"])
        start = "import runpy, sys, webbrowser; webbrowser.open = lambda u: print(u, flush=True) or True; sys.path.insert(0, '.'); runpy.run_path('gui.py', run_name='__main__')"
        p = subprocess.Popen([sys.executable, "-S", "-c", start], cwd=root, stdout=subprocess.PIPE, text=True)
        self.addCleanup(p.stdout.close), self.addCleanup(p.wait), self.addCleanup(p.kill)
        self.here, path = re.match(r"http://([\d.:]+)(/\S+)", p.stdout.readline()).groups()
        self.server = mock.Mock(server_port=int(self.here.split(":")[1]))
        self.ask("GET", path, Cookie=None)
        self.cookie = self.got.getheader("Set-Cookie").split(";")[0]
        self.assertIn("Nothing is waiting on you", self.get("/"))

    def test_quitting_warns_then_stops_the_run(self):
        opened, out = [], io.StringIO()
        os.environ["FAKE_MODE"] = "slow"
        gui.AGENTS.run = run = gui.Run(self.name, fde.agents_command([self.name]))
        self.until((self.box / "beat").exists)
        with mock.patch.object(gui.webbrowser, "open", lambda u: opened.append(u) or True), mock.patch.object(gui.signal, "signal"), contextlib.redirect_stdout(out), \
                mock.patch.object(gui, "time", mock.Mock(sleep=mock.Mock(side_effect=[None, KeyboardInterrupt, KeyboardInterrupt]), time=time.time)):
            self.assertEqual(gui.main(), 0)
        self.assertIn("Press Ctrl+C again", out.getvalue())
        self.assertFalse(run.active)
        code = opened[0].split("code=")[1]
        self.assertNotIn(code, out.getvalue())


if __name__ == "__main__":
    unittest.main()
