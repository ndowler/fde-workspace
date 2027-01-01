"""Local page over fde.py: see what is waiting, read it, decide. Nick starts it himself with `python gui.py`.

The files stay the only record. Everything is read from disk on each load and every change goes through fde.py.
"""
import contextlib
import hashlib
import hmac
import html
import io
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import threading
import time
import unicodedata
import urllib.parse
import webbrowser
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

import fde
from fde import Stop

GET, POST = {}, {}
MAX_BODY = 1_000_000


def page(path):
    """Register a function that shows a page: query in, (title, html) out. It must not change anything."""
    return lambda f: GET.setdefault(path, f)


def action(path):
    """Register a function that changes something: form in, (message, where to go next) out."""
    return lambda f: POST.setdefault(path, f)


# ---------- text to HTML ----------

# characters with no shape of their own that Unicode doesn't class as control or format
BLANK = re.compile("[\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u2800\u3164\ufe00-\ufe0f\uffa0\U000e0100-\U000e01ef]")


def visible(text):
    """Characters that would hide or reorder text on screen become a readable marker."""
    return "".join(f"[U+{ord(c):04X}]" if (unicodedata.category(c) in ("Cc", "Cf", "Zl", "Zp") or BLANK.match(c)) and c not in "\n\t" else c for c in str(text))


def h(text):
    return html.escape(visible(text))


def raw(text):
    """For form values: what comes back must be exactly what is in the file, without markers."""
    return html.escape(str(text))


def url(path, /, **query):
    return path + ("?" + urllib.parse.urlencode(query) if query else "")


def link(text, path, cls="", /, **query):
    return f'<a class="{cls}" href="{h(url(path, **query))}">{h(text)}</a>'


def inline(text):
    """Bold, code and links. Link addresses stay on show, images are never loaded."""
    kept = []

    def keep(markup):
        kept.append(markup)
        return f"\0{len(kept) - 1}\0"

    def anchor(m):
        where = keep(f' <span class="addr">({m[2]})</span>')
        if not re.match(r"https?://", m[2]):
            return m[1] + where
        return keep(f'<a href="{m[2]}" target="_blank" rel="noopener noreferrer">{m[1]}</a>{where}')

    out = re.sub(r"`([^`\n]+)`", lambda m: keep(f"<code>{m[1]}</code>"), h(text))
    out = re.sub(r"(?<!!)\[([^\[\]\n]+)\]\(([^()\s\0]+)\)", anchor, out)
    out = re.sub(r"https?://(?:(?!&(?:quot|lt|gt|#x27);)[^\s\0<])*[\w/]", lambda m: keep(f'<a href="{m[0]}" target="_blank" rel="noopener noreferrer">{m[0]}</a>'), out)
    out = re.sub(r"\*\*(?=\S)(.{1,500}?)(?<=\S)\*\*", r"<strong>\1</strong>", out)
    while "\0" in out:
        out = re.sub(r"\0(\d+)\0", lambda m: kept[int(m[1])], out)
    return out


def markdown(text):
    """Headings, paragraphs, lists, checkboxes, tables and code blocks. Anything else stays visible as text."""
    out, para, items = [], [], []
    lines, i = text.split("\n"), 0

    def flush():
        if para:
            out.append("<p>" + inline("\n".join(para)) + "</p>")
        if items:
            out.append("<ul class='md'>" + "".join(f'<li class="in{min(depth, 4)}">{inline(body)}</li>' for depth, body in items) + "</ul>")
        para.clear(), items.clear()

    if front := re.match(r"---\n.*?\n---(?=\n|$)", text, re.S):
        out.append(f'<pre class="front">{h(front[0])}</pre>')
        i = front[0].count("\n") + 1
    while i < len(lines):
        line = lines[i]
        i += 1
        if fence := re.match(r"\s*(```+)(.*)", line):
            flush()
            body = []
            while i < len(lines) and lines[i].strip() != fence[1]:
                body.append(lines[i])
                i += 1
            i += 1
            label = f'<p class="addr">{h(fence[2].strip())}</p>' if fence[2].strip() else ""
            out.append(f"{label}<pre>{h(chr(10).join(body))}</pre>")
        elif line.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"\|[-:| ]*-[-:| ]*", lines[i].strip()) and lines[i + 1].startswith("|"):
            flush()
            rows = [line]
            i += 1
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            cells = [[c.strip() for c in re.sub(r"^\||\|\s*$", "", r).split("|")] for r in rows]
            out.append(grid([inline(c) for c in cells[0]], [[inline(c) for c in r] for r in cells[1:]]))
        elif head := re.match(r"(#{1,6}) (.+)", line):
            flush()
            level = min(len(head[1]) + 2, 6)  # the page itself uses h1 and h2
            out.append(f"<h{level}>{inline(head[2])}</h{level}>")
        elif item := re.match(r"(\s*)([-*+]|\d+[.)])\s+(.*)", line):
            if para:
                flush()
            body = item[3] if item[2] in "-*+" else f"{item[2]} {item[3]}"
            body = re.sub(r"^\[ \] ", "☐ ", re.sub(r"^\[[xX]\] ", "☑ done: ", body))
            items.append((len(item[1].expandtabs(4)) // 2, body))
        elif not line.strip():
            flush()
        elif items and line[0] in " \t":
            items[-1] = (items[-1][0], items[-1][1] + "\n" + line.strip())
        else:
            if items:
                flush()
            para.append(line)
    flush()
    return "\n".join(out)


def grid(head, rows, cls=""):
    """A table. Every cell is already HTML."""
    if not rows:
        return ""
    return (f'<div class="scroll"><table class="{cls}"><thead><tr>' + "".join(f"<th>{c}</th>" for c in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


def section(title, body, note=""):
    return f"<section><h2>{h(title)}</h2>{f'<p class=note>{h(note)}</p>' if note else ''}{body}</section>" if body else ""


# ---------- files ----------

def listed(eng):
    """The files the page offers for one engagement, by path. Nothing else can be opened."""
    found = [eng / f for f in ("selection.md", "approvals.md", "commitments.md", "effort.md")]
    for s in fde.stages():
        for folder in (eng / s, eng / s / "outbox", eng / s / "playbooks", eng / "context" / s):
            found += fde.top_files(folder) if folder.is_dir() else []
        for message in (eng / s).glob("outbox/*.md"):
            found += attachments(message)
    home = eng.resolve()
    return {p.relative_to(eng).as_posix(): p for p in found
            if p.is_file() and p.name != ".gitkeep" and not p.name.endswith(".part")
            and p.suffix.lower() not in fde.DATA_FILES and home in p.resolve().parents}


def attachments(message):
    """Files named by a message that really are inside its stage folder."""
    base = message.parent.parent.resolve()
    names = fde.words(fde.frontmatter(fde.read(message)).get("attachments", ""))
    return [message.parent.parent / p.relative_to(base) for p in ((base / n).resolve() for n in names) if base in p.parents and p.is_file()]


def pick(eng, path):
    files = listed(eng)
    if path not in files:
        raise Stop("this page doesn't list that file")
    return files[path]


def plain(text):
    """An ask without the command that settles it; the page has a button for that."""
    return re.sub(r": `python fde\.py [^`]*`", "", text)


def document(p, title, source=False, download=""):
    """One file in full: formatted, or exactly as written."""
    if not p.is_file():
        return f'<article class="doc"><header><h2>{h(title)}</h2></header><p>This file is missing.</p></article>'
    try:
        text = fde.read(p)
    except UnicodeDecodeError:
        body = f"<p>Not a text file. {download or 'It cannot be shown here.'}</p>"
    else:
        body = markdown(text) if p.suffix.lower() == ".md" and not source else f"<pre>{h(text)}</pre>"
    return f'<article class="doc"><header><h2>{h(title)}</h2></header>{body}</article>'


def source_switch(path, q):
    """A link that turns Show source on or off for this page."""
    rest = {k: v for k, v in q.items() if k != "source"}
    return link("Show formatted", path, "button", **rest) if q.get("source") else link("Show source", path, "button", **rest, source=1)


@page("/file")
def file_page(q):
    eng = fde.engagement(q.get("eng", ""))
    p = pick(eng, q.get("path", ""))
    get = link("Download it", "/raw", eng=eng.name, path=q["path"])
    return q["path"], (f'<p>{link(eng.name, "/engagement", name=eng.name)} · Read only</p><p>{source_switch("/file", q)}</p>'
                       + document(p, q["path"], q.get("source"), get))


# ---------- Today ----------

NAV = [("/", "Today"), ("/queue", "Queue"), ("/decisions", "Decisions"), ("/impact", "Impact"), ("/week", "Weekly summary")]


@page("/")
def today(q):
    now = fde.survey()
    real, examples = ([e for e in now["engagements"] if e["real"] == flag] for flag in (True, False))
    waiting = needs(real, now)
    out = waiting or '<p class="calm">Nothing is waiting on you.</p>'
    refresh_ = form("/refresh", "/", "", "Refresh portfolio files", False, "inline")
    out += section("Status", (status_table(real) or "<p>No engagements yet.</p>") + refresh_)
    if examples:
        out += ('<div class="examples"><h2>Fictional exercises</h2><p class="note">Made-up engagements, kept apart from real work.</p>'
                + (needs(examples) or "<p>Nothing is waiting on you here.</p>") + status_table(examples) + "</div>")
    return "Today", out


def needs(engagements, now=None):
    """What waits on Nick, by kind and then by engagement."""
    kinds = {"question": [], "decide": [], "other": [], "follow-up": []}
    for e in engagements:
        for stage, ask in e["waits"]:
            kind = {"gate": "decide", "message": "decide", "question": "question", "follow-up": "follow-up", "support": "follow-up"}.get(ask.kind, "other")
            kinds[kind].append((e["name"], ask_row(e["name"], stage, ask)))
    out = section("Questions to answer", by_engagement(kinds["question"]))
    drafts = [("public", draft_row(*d)) for d in now["drafts"]] if now else []
    out += section("Approvals", by_engagement(kinds["decide"] + drafts))
    out += section("Also waiting on you", by_engagement(kinds["other"]))
    if now:
        out += section("Queued work", queue_rows(now["queue"]))
    out += section("Follow-ups", by_engagement(kinds["follow-up"]))
    if now:
        out += section("Unrouted tickets", "".join(ticket_row(t) for t in now["tickets"]))
    return out


def by_engagement(rows):
    out, last = "", None
    for name, row in rows:
        if name != last:
            out += f"<h3>{h(name) if name == 'public' else link(name, '/engagement', name=name)}</h3>"
        out, last = out + row, name
    return out


class Changed(Stop):
    """The files are no longer what the page showed."""


def busy(name):
    """Why this engagement can't be changed from the page right now, or nothing."""
    run = AGENTS.run
    return f"The agents are working on {name}. Wait for them to finish, or stop them first." if run and run.active and run.name == name else ""


def stamp(*paths):
    """What these files hold right now, so a change after they were shown can be refused."""
    held = [(p.name, hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None) for p in paths]
    return hashlib.sha256(repr(held).encode()).hexdigest()


def unchanged(form, *paths):
    if not hmac.compare_digest(form.get("shown", "").encode(), stamp(*paths).encode()):
        raise Changed("This changed since the page showed it. Nothing was recorded. The current version is below; read it again, then decide.")


def form(target, back, body, button, main=False, cls="", /, **hidden):
    """A form for one action. `back` is where a refusal is shown. The key makes a second click on the same form harmless."""
    hidden = {**hidden, "back": back, "key": secrets.token_urlsafe(12)}
    return (f'<form method="post" action="{target}" class="{cls}">' + "".join(f'<input type="hidden" name="{h(k)}" value="{raw(v)}">' for k, v in hidden.items())
            + body + f'<button class="{"main" if main else ""}">{h(button)}</button></form>')


def words_box(label, name="said", hint=""):
    """An empty, required box for Nick's own words."""
    return f'<label>{h(label)}{f"<small>{h(hint)}</small>" if hint else ""}<textarea name="{name}" required></textarea></label>'


def more(label, body, open_=False):
    return f"<details{' open' if open_ else ''}><summary>{h(label)}</summary>{body}</details>"


def row(main, side=""):
    return f'<div class="row"><div>{main}</div><div class="do">{side}</div></div>'


def ask_row(name, stage, ask):
    eng = fde.engagement(name)
    where = f"<br><small>{h(stage)}</small>" if stage in fde.stages() else ""
    if ask.kind == "question":
        return row(f"{inline(ask.item)}{where}" + form("/answer", "/", words_box("Your answer"), "Save answer", eng=name, stage=stage,
                                                      question=ask.item, shown=stamp(eng / stage / "questions.md")))
    if ask.kind in ("gate", "message"):
        return row(f"{inline(ask[0].upper() + plain(ask)[1:])}<br><small>{h(ask.item)}</small>", link("Review", "/review", "button main", eng=name, item=ask.item))
    if ask.kind == "broken message":
        return row(f"{inline(ask)}{where}", link("Open", "/review", "button", eng=name, item=ask.item))
    if ask.kind == "follow-up":
        return row(f"{inline(ask)}{where}" + more("Close it", close_form(eng, ask.item, "/")))
    if ask.kind == "support":
        return row(f"{inline(ask)}{where}" + more("Request an update", change_form(eng, "7-operate", "support-log.md", "/", about=ask.item)))
    return row(f"{inline(ask)}{where}")


def draft_row(name, problems, figures):
    about = f"Blocked: {', '.join(problems)}" if problems else f"Figures in it: {', '.join(figures) or 'none'}"
    return row(f"{h(name)}<br><small>{h(about)}</small>", link("Open" if problems else "Review", "/review", "button" if problems else "button main", eng="public", item=name))


def queue_rows(queue):
    out = "".join(row(f"{h(c['candidate'])}<br><small>{h(c['team'])}, score {c['score']}, ready to start</small>", link("Decide", "/queue", "button main")) for c in queue if c["ready"])
    rest = sum(not c["ready"] for c in queue)
    return out + (row(f"{rest} more {'candidate needs its' if rest == 1 else 'candidates need their'} own discovery first", link("Open queue", "/queue", "button")) if rest else "")


def ticket_row(line):
    ref = re.match(fde.TICKET, line)
    return row(inline(line) + (f"<br><code>python fde.py route {h(ref[0])} &lt;engagement, new or ignore&gt;</code>" if ref else ""))


def status_table(engagements):
    return grid(["Engagement", "Stage", "Sensitivity", "Blocker", "Next for you", ""],
                [[link(e["name"], "/engagement", name=e["name"]), h(e["stage"]), h(e["level"]), inline(e["blocker"]), inline(plain(e["next"])), move_button(e)] for e in engagements], "status")


def move_button(e, back="/", both=False):
    """Advance when the stage is ready, Run agents when there is work for them, or the extract when they need that first."""
    run = form("/run", back, "", "Run agents", False, "inline", eng=e["name"])
    if e["ready"]:
        return form("/advance", back, "", "Advance", True, "inline", eng=e["name"], stage=e["stage"]) + (" " + run if both else "")
    eng = fde.engagement(e["name"])
    if e["stage"] == "0-intake" and fde.frontmatter(extract_text(eng)).get("reviewed") != "yes" and not (eng / "0-intake/tickets.md").is_file():
        return link("Write the extract", "/extract", "button", eng=e["name"])
    return run if e["blocker"] not in ("none", "unallocated") else ""


# ---------- Engagement ----------

EXTRAS = []  # sections later parts of this file add to the engagement page


@page("/engagement")
def engagement_page(q):
    eng = fde.engagement(q.get("name", ""))
    now = next(e for e in fde.survey()["engagements"] if e["name"] == eng.name)
    choice, at = fde.selection(eng), fde.current(eng)
    steps = ""
    for s in fde.stages():
        state = ("done" if (eng / "context" / s).is_dir() else "now" if s == at else
                 "skipped" if s[0] in "345" and choice and choice.get("route") != "build" else "not started")
        current = ' aria-current="step"' if state == "now" else ""
        steps += f'<li class="{state.split()[0]}"{current}>{h(s)}<small>{state}</small></li>'
    out = f'<ol class="stages">{steps}</ol><p>{h(now["stage"])} · sensitivity {h(now["level"])} {move_button(now, url("/engagement", name=eng.name), True)}</p>'
    if at:
        problems, asks = fde.check(eng, at)
        missing = [f"<li>To fix: {inline(p)}</li>" for p in problems] + [f"<li>Waiting on you: {inline(plain(a))}</li>" for a in asks]
        out += section("What this stage still needs", f"<ul>{''.join(missing)}</ul>" if missing else "<p>Nothing. It is ready to advance.</p>")
        if at == "queued":
            out += "".join(section(f"Allocate: {c}", start_form(eng, c, url("/engagement", name=eng.name))) for c in fde.ranked(eng) if c == measured(eng))
    if at == "0-intake":
        out += section("Extract", f"<p>{link('Open the extract form', '/extract', 'button', eng=eng.name)}</p>", "Your reviewed, team-level summary. Editable until intake closes.")
    out += needs([now])
    for extra in EXTRAS:
        out += extra(eng, q)
    groups = {}
    for path in listed(eng):
        groups.setdefault(path.split("/")[1] + ", handed off" if path.startswith("context/") else path.split("/")[0] if "/" in path else "Records", []).append(path)
    out += section("Files", "".join(f"<h3>{h(g)}</h3><ul class=files>" + "".join(f"<li>{file_link(eng, p)}</li>" for p in paths) + "</ul>" for g, paths in sorted(groups.items())), "Read only.")
    return eng.name, out


def file_link(eng, path):
    if re.fullmatch(r"[0-9]-[a-z]+/outbox/[^/]+\.md", path):
        return link(path, "/review", eng=eng.name, item=path)
    return link(path, "/file", eng=eng.name, path=path)


# ---------- Review ----------

ASKS = {"2-prioritize": ("Approve build order", "This settles the ranking. It doesn't start any work; you allocate that separately."),
        "3-design": ("Approve spec", "The build starts from exactly these files."),
        "5-deploy": ("Approve release", "This records your yes for this exact revision. It doesn't deploy anything.")}


def subject(name, item):
    """What one decision is about: the files on show, and the fingerprint `approve` will log. The fingerprint is
    taken before the files are read, so a change in between can only lead to a refusal."""
    if name == "public":
        draft = fde.public_draft(item)
        return SimpleNamespace(kind="public", eng=None, item=draft.name, digest=fde.fingerprint([draft]), broken="",
                               files=[draft, fde.ROOT / "public/reviews" / draft.name])
    eng = fde.engagement(name)
    if "/" in item:
        message, broken, digest = pick(eng, item), "", ""
        if message.parent.name != "outbox":
            raise Stop("that is not a message")
        try:
            digest = fde.message_digest(message)
        except Stop as e:
            broken = str(e)
        return SimpleNamespace(kind="message", eng=eng, item=item, stage=item.split("/")[0], digest=digest, broken=broken, files=[message, *attachments(message)])
    stage = fde.stage_name(item)
    if stage not in ASKS:
        raise Stop(f"{stage} has nothing to approve")
    if stage != fde.current(eng):
        raise Stop(f"{name} is at {fde.current(eng) or 'the end'}, not {stage}")
    folder, spec, digest, broken = eng / stage, fde.stages()[stage], "", ""
    files = fde.gate_files(folder, spec)
    if "review.md" in fde.words(spec["outputs"]):
        files = files + [folder / "review.md"]
    if stage == "5-deploy":
        files = files + [eng / "context/4-build/build-log.md", eng / "context/4-build/review.md"]
    try:
        digest = fde.gate_digest(folder, spec)
    except (OSError, KeyError) as e:
        broken = f"cannot verify this yet: {e}"
    return SimpleNamespace(kind="gate", eng=eng, item=stage, stage=stage, digest=digest, broken=broken, files=files)


@page("/review")
def review_page(q):
    it = subject(q.get("eng", ""), q.get("item", ""))
    shown = stamp(*it.files)
    back = url("/review", eng=q["eng"], item=it.item)
    home = it.eng or fde.ROOT
    out = "" if not it.eng else f"<p>{link(it.eng.name, '/engagement', name=it.eng.name)} · {h(it.stage)}</p>"
    out += f"<p>{source_switch('/review', q)}</p>"
    if it.kind == "message":
        about = fde.frontmatter(fde.read(it.files[0]))
        rows = [("To", about.get("to", "")), ("Channel", about.get("channel", "")), ("Subject", about.get("subject", ""))]
        rows = [("Posts to ticket", about["ticket"])] + [r for r in rows if r[1]] if about.get("ticket") else rows
        opens = [link(p.relative_to(it.eng).as_posix(), "/file", eng=it.eng.name, path=p.relative_to(it.eng).as_posix()) for p in it.files[1:]]
        out += section("Message", facts(rows, "Attachments", ", ".join(opens) or h(about.get("attachments") or "none declared")))
    if it.kind == "gate" and it.stage == "5-deploy":
        notes, log, passed = (fde.frontmatter(fde.read(p)) if p.is_file() else {} for p in (it.files[0], it.files[2], it.files[3]))
        out += section("What would be released", facts([("Target", notes.get("target", "missing")), ("Product", log.get("repo", "missing")), ("Commit", log.get("commit", "missing")),
                                                        ("Reviewed revision", passed.get("reviewed", "missing"))]))
    for p in it.files:
        path = p.relative_to(home).as_posix()
        if it.kind == "message" and p != it.files[0]:
            out += document(p, f"Attachment: {path}", q.get("source") or p.suffix.lower() != ".md", link("Download it", "/raw", eng=it.eng.name, path=path))
        else:
            out += document(p, path, q.get("source"))
    if it.kind == "public":
        return f"Public draft: {it.item}", out + public_decision(it, back, shown)
    out += asked_changes(it.eng / it.stage)
    return "Review: " + (fde.stages()[it.stage]["gate_name"] if it.kind == "gate" else it.item), out + decision(it, back, shown)


def facts(rows, last="", body=""):
    return '<dl class="facts">' + "".join(f"<dt>{h(k)}</dt><dd>{h(v)}</dd>" for k, v in rows) + (f"<dt>{h(last)}</dt><dd>{body}</dd>" if last else "") + "</dl>"


def approval(it, back, shown, button, note):
    return section("Your decision", form("/approve", back, words_box("Your decision and why, in your own words"), button, True,
                                         eng=it.eng.name if it.eng else "public", item=it.item, seen=it.digest, shown=shown), note)


def decision(it, back, shown):
    eng, folder = it.eng, it.eng / it.stage
    if it.kind == "gate":
        problems, asks = fde.check(eng, it.stage)
        ready = any(a.kind == "gate" for a in asks) and not it.broken
        blocked = [f"To fix: {p}" for p in problems] + [f"Waiting on you: {plain(a)}" for a in asks if a.kind != "gate"] + ([it.broken] if it.broken else [])
        button, note = ASKS[it.stage]
        targets = [p.name for p in fde.gate_files(folder, fde.stages()[it.stage])]
        done = not ready and it.digest and fde.approved(eng / "approvals.md", it.stage, it.digest)
    else:
        done = it.item not in fde.outbox(eng, folder)
        ticket = fde.frontmatter(fde.read(it.files[0])).get("ticket")
        blocked = [it.broken] if it.broken else ["You asked for a change to this message. It can be approved once the agent has made it."] if fde.change_wanted(it.files[0]) else []
        ready = not done and not blocked
        button, note = (f"Approve and post to {ticket}", f"This posts the text above to {ticket} straight away.") if ticket else ("Approve; I'll send it myself", "Nothing is sent. This records your yes.")
        targets = [f"outbox/{it.files[0].name}"]
    if done:
        return section("Your decision", "<p>Already approved as it stands.</p>")
    out = approval(it, back, shown, button, note) if ready else section("Not ready for your decision", "<ul>" + "".join(f"<li>{inline(b)}</li>" for b in blocked) + "</ul>")
    return out + section("Request changes", change_form(eng, it.stage, targets, back))


def public_decision(it, back, shown):
    try:
        problems, figures = fde.public_problems(it.files[0]), fde.scan(it.files[0])[1]
    except (Stop, re.error) as e:
        problems, figures = [str(e)], []
    out = section("Figures in it", "<ul>" + "".join(f"<li>{h(f)}</li>" for f in figures or ["none found"]) + "</ul>")
    if fde.approved(fde.ROOT / "public/approvals.md", it.item, it.digest):
        out += section("Your decision", "<p>Already approved as it stands.</p>")
    elif problems:
        out += section("Not ready for your decision", "<ul>" + "".join(f"<li>{h(p)}</li>" for p in problems) + "</ul>")
    else:
        out += approval(it, back, shown, "Approve public draft", "This records your yes. It doesn't publish anything.")
    return out + section("Request changes", f'<label>What is wrong<textarea id="ask">Change public/{h(it.item)}: </textarea></label><button type="button" data-copy="ask">Copy</button>',
                         "Drafts have no stage folder, so nothing is saved here. Copy your text and give it to the librarian in Claude Code.")


def asked_changes(folder):
    path = folder / "changes.md"
    return document(path, "Changes you asked for, and what was done") if path.is_file() else ""


def change_form(eng, stage, files, back, about=""):
    files = [files] if isinstance(files, str) else files
    pick_one = f'<input type="hidden" name="file" value="{raw(files[0])}">'
    if len(files) > 1:
        pick_one = '<label>File<select name="file" required><option value="">Choose</option>' + "".join(f"<option>{h(f)}</option>" for f in files) + "</select></label>"
    return form("/changes", back, pick_one + words_box("What is wrong"), "Request changes", eng=eng.name, stage=stage, about=about,
                shown=stamp(*(eng / stage / f for f in [*files, "changes.md"])))


@action("/approve")
def approve(f):
    it = subject(f.get("eng", ""), f.get("item", ""))
    unchanged(f, *it.files)
    fde.approve(f["eng"], it.item, f.get("said", ""), f.get("seen", ""))
    return f"Approved: {it.item}", "/"


@action("/answer")
def answer(f):
    eng, stage = fde.engagement(f.get("eng", "")), fde.stage_name(f.get("stage", ""))
    unchanged(f, eng / stage / "questions.md")
    fde.answer(eng.name, stage, f.get("question", ""), f.get("said", ""))
    return "Answer saved.", "/"


CHANGES = "# Changes Nick asked for\n\nThe stage agent makes the change, ticks the item and adds a line saying what it did.\n\n"


@action("/changes")
def request_changes(f):
    """Nick's request, for the stage's agent to carry out and tick."""
    eng, stage, name, about = fde.engagement(f.get("eng", "")), fde.stage_name(f.get("stage", "")), f.get("file", ""), f.get("about", "")
    folder, gate = eng / stage, fde.words(fde.stages()[stage].get("gate", ""))
    if name == "support-log.md":
        fine = stage == "7-operate" and any(a.kind == "support" and a.item == about for a in fde.followups(eng))
    elif name.startswith("outbox/"):
        fine = f"{stage}/{name}" in fde.outbox(eng, folder)
    else:
        fine = stage == fde.current(eng) and name in gate
    if not fine:
        raise Stop("changes can be requested for the current stage's approval files, messages you haven't approved and open support rows")
    unchanged(f, *(folder / n for n in (gate if name in gate else [name])), folder / "changes.md")
    said = fde.one_line("the request", f.get("said", ""))
    if not said:
        raise Stop("say what is wrong")
    path = folder / "changes.md"
    text = fde.read(path).rstrip("\n") + "\n" if path.is_file() else CHANGES
    subject_row = f'"{" ".join(about.split())}": ' if about else ""
    fde.write(path, f"{text}- [ ] {datetime.now():%Y-%m-%d} `{name}`: {subject_row}{said}\n")
    fde.status(quiet=True)
    return f"Change requested for {name}. Run the agents on {eng.name} to have it made.", url("/engagement", name=eng.name)


# ---------- moving work ----------

@action("/refresh")
def refresh(f):
    fde.status(quiet=True)
    return "Portfolio files rebuilt.", "/"


@action("/advance")
def advance(f):
    eng = fde.engagement(f.get("eng", ""))
    with fde.transition():
        if fde.current(eng) != f.get("stage"):  # a second click must not close the next stage too
            raise Stop(f"{eng.name} is now at {fde.current(eng) or 'the end'}")
        fde.advance(eng.name)
    return f"{eng.name}: {f['stage']} finished. Now at {fde.current(eng) or 'the end'}.", url("/engagement", name=eng.name)


def measured(eng):
    return fde.frontmatter(fde.read(eng / "context/1-discover/baseline.md")).get("candidate")


def allocation_basis(eng):
    return [eng / "context/2-prioritize/build-order.md", eng / "context/1-discover/baseline.md"]


ROUTES = {"stop": "close it with your reason", "simplify": "change a process", "enable": "train the team", "reuse": "adopt something that exists", "build": "design and build software"}


def start_form(eng, candidate, back):
    routes = "".join(f'<option value="{r}">{r}: {ROUTES[r]}</option>' for r in fde.ROUTES)
    return form("/start", back, f'<label>Route<select name="route" required><option value="">Choose</option>{routes}</select></label>' + words_box("Your decision and why, in your own words"),
                "Record this decision", True, eng=eng.name, candidate=candidate, shown=stamp(*allocation_basis(eng)))


@page("/queue")
def queue_page(q):
    now, out = fde.survey(), ""
    use = [(f"{pool.title()} in use", f"{len(names)} of {limit} ({', '.join(names) or 'none'})") for pool, (names, limit) in now["slots"].items()]
    for i, c in enumerate(now["queue"], 1):
        eng = fde.engagement(c["source"])
        about = f"<p>{h(c['team'])} · score {c['score']} · from {link(eng.name, '/engagement', name=eng.name)} · {link('build order', '/file', eng=eng.name, path='context/2-prioritize/build-order.md')}</p>"
        if c["ready"]:
            body = more("Ready to start: choose a route", start_form(eng, c["candidate"], "/queue"), i == 1)
        else:
            body = more("Needs its own discovery: create the engagement", form("/new", "/queue", field("Short name", "short", hint="The folder becomes <team>-<short name>"), "Create engagement",
                                                                             team=c["team"], after=eng.name, candidate=c["candidate"]))
        out += section(f"{i}. {c['candidate']}", about + body)
    return "Queue", section("Slots", facts(use)) + (out or "<p>No unallocated candidates.</p>")


@action("/start")
def start(f):
    eng = fde.engagement(f.get("eng", ""))
    unchanged(f, *allocation_basis(eng))
    with fde.transition():
        fde.start(eng.name, f.get("candidate", ""), f.get("route", ""), f.get("said", ""))
    return f"Recorded: {f['route']} for {f['candidate']}.", url("/engagement", name=eng.name)


# ---------- New engagement and the extract ----------

def field(label, name, kind="text", value="", hint="", required=True):
    return (f'<label>{h(label)}{f"<small>{h(hint)}</small>" if hint else ""}'
            f'<input type="{kind}" name="{name}" value="{raw(value)}"{" required" if required else ""}></label>')


@page("/new")
def new_page(q):
    return "New engagement", section("Which team?", form("/new", "/new", field("Team name", "team", hint="The team, not a person")
                                     + field("Short name (optional)", "short", hint="Tells this engagement from the team's others", required=False), "Create engagement", True))


@action("/new")
def new(f):
    team, short = " ".join(f.get("team", "").split()), f.get("short", "").strip() or "first"
    fde.new_engagement(team, short, f.get("after") or None, f.get("candidate") or None)
    fde.status(quiet=True)
    return "Engagement created. Next: write what you learned about the team.", url("/extract", eng=f"{fde.slug(team)}-{fde.slug(short)}", team=team)


PARTS = {"Team": ("team", ""), "Sponsor role": ("sponsor", "Who can say yes. A role, not a name"), "The task": ("task", "What the team does today, step by step if you know it"),
         "What goes wrong": ("wrong", "Friction, errors, delays, work people dislike")}


def extract_text(eng):
    path = eng / "0-intake/extract.md"
    return fde.read(path) if path.is_file() else ""


def build_extract(v):
    counts = "".join(f"| {d} | {n} | {s} |\n" for d, n, s in v["counts"])
    return (f"---\nreviewed: {v['reviewed']}\n---\n# Team-level extract\n\n" + "".join(f"## {title}\n{v[key]}\n\n" for title, (key, _) in PARTS.items())
            + "## Dated counts\n| Date | Count | Source |\n|---|---|---|\n" + counts)


def parse_extract(text):
    """The form's fields, or None for an extract that was written another way."""
    titles = "\n\n".join(rf"## {t}\n(.*?)" for t in PARTS)
    m = re.fullmatch(rf"---\nreviewed: (\w+)\n---\n# Team-level extract\n\n{titles}\n\n## Dated counts\n(.*)", text, re.S)
    if not m:
        return None
    v = {"reviewed": m[1], **{key: m[i] for i, (key, _) in enumerate(PARTS.values(), 2)},
         "counts": [tuple(r.values()) for r in fde.table(m[6], "Date")]}
    return v if build_extract(v) == text else None


@page("/extract")
def extract_page(q):
    eng = fde.engagement(q.get("eng", ""))
    text, typed = extract_text(eng), q.get("typed", {})
    top = f"<p>{link(eng.name, '/engagement', name=eng.name)}</p>"
    if fde.current(eng) != "0-intake":
        return "Extract", top + "<p>Intake is closed, so this is read only.</p>" + document(eng / "0-intake/extract.md", "0-intake/extract.md")
    blank = not text or text == fde.read(fde.ROOT / "stages/0-intake/templates/extract.md")
    focus = eng / "0-intake/focus.md"
    team = fde.frontmatter(fde.read(focus))["team"] if focus.exists() else q.get("team", "")
    v = {"team": team, "sponsor": "", "task": "", "wrong": "", "counts": []} if blank else parse_extract(text)
    if v is None or "text" in typed:
        rest = typed.get("text", re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.S))
        front = re.match(r"---\n.*?\n---(?=\n|$)", text, re.S)
        body = f'<pre class="front">{h(front[0])}</pre>' if front else ""
        body += f'<label>Extract<textarea name="text" rows="24" required>{raw(rest.strip())}</textarea></label>'
    else:
        v = {**v, **typed}
        body = "".join(field(t, key, value=v[key], hint=hint, required=False) if key in ("team", "sponsor") else
                       f"<label>{t}<small>{h(hint)}</small><textarea name=\"{key}\">{raw(v[key])}</textarea></label>" for t, (key, hint) in PARTS.items())
        counts = read_counts(typed) if typed else v["counts"]
        body += "<h3>Dated counts</h3><p class=note>What was counted, when, and where the number comes from. Leave unused rows empty.</p>"
        for i, (d, n, s) in enumerate(counts + [("", "", "")] * 3):
            body += (f'<div class="short">{field(f"Date {i + 1}", f"date{i}", "date", d, required=False)}{field("Count", f"count{i}", value=n, required=False)}'
                     f'{field("Source", f"source{i}", value=s, required=False)}</div>')
    body += '<label><input type="checkbox" name="reviewed" value="yes">I reviewed this: team level only, nothing that identifies a person</label>'
    note = "A reviewed, team-level summary only. Use roles, not names: this page can't recognize a name in ordinary text. No raw notes, transcripts, exports or employee details."
    state = "" if blank else f"<p>Saved now as <strong>reviewed: {h(fde.frontmatter(text).get('reviewed', 'no'))}</strong>. Saving again without the tick makes it a draft.</p>"
    return "Extract", top + section("What you learned", state + form("/extract", url("/extract", eng=eng.name), body, "Save extract", True, eng=eng.name, shown=stamp(eng / "0-intake/extract.md")), note)


def read_counts(f):
    keys = sorted(int(k[4:]) for k in f if re.fullmatch(r"date\d{1,3}", k))
    rows = [tuple(" ".join(f.get(f"{part}{i}", "").replace("|", "/").split()) for part in ("date", "count", "source")) for i in keys]
    return [r for r in rows if any(r)]


@action("/extract")
def save_extract(f):
    eng = fde.engagement(f.get("eng", ""))
    path = eng / "0-intake/extract.md"
    if fde.current(eng) != "0-intake":
        raise Stop("intake is closed, so the extract is read only")
    unchanged(f, path)
    reviewed = "yes" if f.get("reviewed") == "yes" else "no"
    if "text" in f:
        front = re.match(r"---\n(.*?)\n---(?=\n|$)", extract_text(eng), re.S)
        kept = "".join(f"{x}\n" for x in front[1].split("\n") if not re.match(r"\s*reviewed\s*:", x)) if front else ""
        text = f"---\nreviewed: {reviewed}\n{kept}---\n{f['text'].strip()}\n"
        if not f["text"].strip():
            raise Stop("the extract is empty")
    else:
        v = {key: f.get(key, "").strip() for key, _ in PARTS.values()}
        counts = read_counts(f)
        if any(not all(r) or not re.fullmatch(r"\d{4}-\d\d-\d\d", r[0]) for r in counts):
            raise Stop("each count needs a date, a number and a source")
        if reviewed == "yes" and not all(v.values()):
            raise Stop("fill in the team, sponsor role, task and what goes wrong before marking it reviewed. Untick the box to save a draft")
        text = build_extract({**v, "reviewed": reviewed, "counts": counts})
    if issues := fde.unsafe_text("the extract", text):
        raise Stop("; ".join(issues) + ". Nothing was saved")
    fde.write(path, text)
    fde.status(quiet=True)
    return ("Extract saved and marked reviewed." if reviewed == "yes" else "Draft saved. Agents won't read it until you mark it reviewed."), url("/engagement", name=eng.name)


# ---------- follow-ups and effort ----------

def close_form(eng, action_text, back):
    return form("/close", back, words_box("Evidence", "evidence", "What shows it is done. Today's date is added in front."), "Close follow-up",
                eng=eng.name, item=action_text, shown=stamp(eng / "commitments.md"))


@action("/close")
def close(f):
    eng = fde.engagement(f.get("eng", ""))
    unchanged(f, eng / "commitments.md")
    fde.close(eng.name, f.get("item", ""), f.get("evidence", ""))
    return f"Closed: {f['item']}", url("/engagement", name=eng.name)


def commitments_part(eng, q):
    try:
        rows = fde.commitments(eng)
    except Stop as e:
        return section("Commitments", f"<p>{h(e)}</p>")
    here = url("/engagement", name=eng.name)
    return section("Commitments", grid(["Action", "Owner", "Due or trigger", "Evidence"],
                   [[inline(r["Action"]), h(r["Owner"]), h(r["Due or trigger"]), inline(r["Evidence"]) or more("Open. Close it", close_form(eng, r["Action"], here))] for r in rows]) or "<p>None recorded.</p>")


def effort_part(eng, q):
    here, today_ = url("/engagement", name=eng.name), f"{datetime.now():%Y-%m-%d}"
    try:
        days = fde.effort_days(eng)
    except Stop as e:
        return section("Effort", f"<p>{h(e)}</p>")
    typed = q.get("typed", {})
    day = q.get("day") or (typed["date"] if any(r["Date"] == typed.get("date") for r in days) else today_)
    known = next((r for r in days if r["Date"] == day), None)
    boxes = "".join(field(label, key, "number", known[column] if known else "") for label, key, column in
                    zip(("Minutes", "Interventions", "Waiting days"), ("minutes", "interventions", "waiting"), fde.EFFORT_COLUMNS))
    ask = form("/effort", here, f'<div class="short">{field("Date", "date", "date", day)}{boxes}</div>', "Correct this day" if known else "Log this day",
               eng=eng.name, showed=day, shown=stamp(eng / "effort.md"))
    table = grid(["Date", *fde.EFFORT_COLUMNS, ""], [[h(r["Date"]), *(h(r[c]) for c in fde.EFFORT_COLUMNS), link("Correct", "/engagement", name=eng.name, day=r["Date"])] for r in days])
    return section("Effort", ask + table, "Only what you observed. Approvals count as interventions." + (f" {day} is already logged; its values are shown." if known else ""))


@action("/effort")
def log_effort(f):
    eng = fde.engagement(f.get("eng", ""))
    unchanged(f, eng / "effort.md")
    day = f.get("date", "")
    if day != f.get("showed") and any(r["Date"] == day for r in fde.effort_days(eng)):
        raise Stop(f"{day} is already logged. Its values are in the form now; correct them there. Nothing was changed")
    fde.effort(eng.name, day, *(f.get(k, "") for k in ("minutes", "interventions", "waiting")))
    return f"Logged {day}.", url("/engagement", name=eng.name)


EXTRAS += [commitments_part, effort_part]


# ---------- Decisions ----------

def real_date(text):
    """The day a record names, or None. Nothing is guessed."""
    try:
        return datetime.strptime(text.strip()[:10], "%Y-%m-%d").date() if re.match(r"\d{4}-\d\d-\d\d(?!\d)", text.strip()) else None
    except ValueError:
        return None


def still_counts(eng, item, digest):
    """Whether the files behind an approval are the ones that were approved."""
    try:
        if eng is None:
            return digest == fde.fingerprint([fde.public_draft(item)])
        if "/" in item:
            return digest == fde.message_digest(eng / item)
        return digest == fde.gate_digest(eng / item, fde.stages()[item])
    except (Stop, OSError, KeyError, ValueError):
        return False


def decisions(only=None):
    """Every recorded decision, newest first; rows without a real date come last."""
    out = []

    def add(log, name, eng):
        for r in fde.table(fde.read(log), "Date") if log.is_file() else []:
            note = "Counts" if still_counts(eng, r["Item"], r["Fingerprint"]) else "File changed since, so it no longer counts"
            out.append(dict(date=r["Date"], name=name, item=r["Item"], said=r["Nick said"], note=note, kind="Approved"))

    for eng in fde.engagements():
        if only in (None, eng.name):
            add(eng / "approvals.md", eng.name, eng)
            for p in [eng / "selection.md", *sorted(eng.glob("_archive/*/selection.md"))]:
                if p.is_file():
                    meta = fde.frontmatter(fde.read(p))
                    said = re.sub(r"^---\n.*?\n---\n?", "", fde.read(p), count=1, flags=re.S).strip()
                    note = "Counts" if p.parent == eng else "Archived when the stage was reopened"
                    out.append(dict(date=meta.get("date", "Not dated"), name=eng.name, item=f"{meta.get('route')}: {meta.get('candidate')}", said=said, note=note, kind="Allocated"))
    if only in (None, "public"):
        add(fde.ROOT / "public/approvals.md", "public", None)
    dated = sorted((d for d in out if real_date(d["date"])), key=lambda d: d["date"], reverse=True)
    return dated + [d for d in out if not real_date(d["date"])]


def decision_table(rows):
    return grid(["Date", "Engagement", "Decision", "Your words", "Today"], [[h(d["date"]), h(d["name"]), f"{h(d['kind'])}: {h(d['item'])}", h(d["said"]), h(d["note"])] for d in rows])


@page("/decisions")
def decisions_page(q):
    names, only = [e.name for e in fde.engagements()] + ["public"], q.get("eng") or None
    options = "".join(f"<option{' selected' if n == only else ''}>{h(n)}</option>" for n in names)
    pick_one = f'<form method="get" action="/decisions"><label>Engagement<select name="eng"><option value="">All</option>{options}</select></label><button>Filter</button></form>'
    return "Decisions", pick_one + section("Recorded decisions", decision_table(decisions(only)) or "<p>None recorded.</p>", "Read only. Newest first; rows without a real date are at the end.")


EXTRAS.append(lambda eng, q: section("Decisions", decision_table(decisions(eng.name)) or "<p>None recorded.</p>"))


# ---------- Impact ----------

def impact_of(eng):
    """One engagement's handed-off baseline and result, with what is missing called unmeasured."""
    before, after = (fde.frontmatter(fde.read(p)) if p.is_file() else {} for p in (eng / "context/1-discover/baseline.md", eng / "context/8-measure/impact.md"))
    _, minutes, _, _, _, hours, ratio, owned = fde.performance(eng)
    get = lambda source, key: source.get(key) or "unmeasured"
    return dict(name=eng.name, outcome=get(before, "outcome"), before=get(before, "outcome_before"), after=get(after, "outcome_after"),
                measures=[(label, get(before, key), get(after, key)) for label, key in (("Time", "time_spent"), ("Volume", "volume"), ("Errors", "error_rate"))],
                hours=hours, minutes=minutes, ratio=ratio, owned=owned, measured_on=after.get("measured_on") or "not measured", done=bool(after))


def logged(minutes):
    return f"{minutes / 60:.1f}" if isinstance(minutes, int) else "not logged" if minutes == "—" else minutes


def impact_table(engagements):
    rows = []
    for i in map(impact_of, engagements):
        change = lambda a, b: f"{h(a)}<br><small>now</small> {h(b)}"
        full = "<br>" + link("Full impact file", "/file", eng=i["name"], path="context/8-measure/impact.md") if i["done"] else ""
        rows.append([link(i["name"], "/engagement", name=i["name"]) + full, f"<small>{h(i['outcome'])}</small><br>{change(i['before'], i['after'])}", *(change(a, b) for _, a, b in i["measures"]),
                     h(i["hours"]), h(logged(i["minutes"])), h("not known" if i["ratio"] == "—" else i["ratio"]), h(i["owned"]), h(i["measured_on"])])
    return grid(["Engagement", "Original outcome", "Time", "Volume", "Errors", "Hours returned", "My logged hours", "Returned per hour of mine", "Team can maintain it", "Measured"], rows)


@page("/impact")
def impact_page(q):
    real = [e for e in fde.engagements() if not e.name.startswith("example-")]
    examples = [e for e in fde.engagements() if e.name.startswith("example-")]
    rows = [fde.performance(e) for e in real]
    hours = [float(r[5]) for r in rows if re.fullmatch(r"-?\d+(?:\.\d+)?", r[5])]
    minutes = [r[1] for r in rows if isinstance(r[1], int)]
    totals = facts([("Hours returned", f"{sum(hours):g}, from {len(hours)} of {len(rows)} engagements; the rest are unmeasured" if hours else "unmeasured"),
                    ("My logged hours", f"{sum(minutes) / 60:.1f}, from {len(minutes)} of {len(rows)} engagements" if minutes else "not logged"),
                    ("Teams that can maintain it", fde.ownership(rows))])
    out = section("Totals", totals) + section("Engagements", impact_table(real) or "<p>No engagements yet.</p>", "Baseline first, then the latest measurement.")
    if examples:
        out += f'<div class="examples"><h2>Fictional exercises</h2><p class="note">Not in any total.</p>{impact_table(examples)}</div>'
    return "Impact", out


# ---------- Weekly summary ----------

def week_text(day):
    """Plain text from dated records in one Monday to Sunday week, and where things stand now."""
    first, now = day - timedelta(days=day.weekday()), fde.survey()
    last, today_ = first + timedelta(days=6), datetime.now().date()
    within = lambda text: (d := real_date(text)) is not None and first <= d <= last
    real = [e for e in fde.engagements() if not e.name.startswith("example-")]
    out = [f"FDE week {first} to {last}", "Internal. Not cleared for public use."]

    def part(title, lines, none="None recorded."):
        out.extend(["", title, *([f"- {x}" for x in lines] or [none])])

    part("Decisions and allocations", [f"{d['date'][:10]} {d['name']}: {d['kind'].lower()} {d['item']}. \"{' '.join(d['said'].split())}\""
                                       for d in reversed(decisions()) if within(d["date"]) and not d["name"].startswith("example-")])
    follow, broken = {}, []
    for e in real:
        try:
            follow[e.name] = fde.commitments(e)
        except Stop as err:
            broken.append(f"{e.name}: {err}")
    part("Follow-ups closed", [f"{e}: {r['Action']}. {r['Evidence']}" for e, rows in follow.items() for r in rows if within(r["Evidence"])])
    part("Results measured", [f"{i['name']}, {i['measured_on']}: {i['outcome']}: {i['before']}; now {i['after']}. Hours returned: {i['hours']}. Team can maintain it: {i['owned']}"
                              for i in map(impact_of, real) if within(i["measured_on"])])
    days = []
    for e in real:
        try:
            days += [(e.name, r) for r in fde.effort_days(e) if within(r["Date"])]
        except Stop as err:
            broken.append(f"{e.name}: {err}")
    try:
        sums = [sum(int(r[c]) for _, r in days) for c in fde.EFFORT_COLUMNS]
        part("My time", [f"{sums[0]} minutes, {sums[1]} interventions, {sums[2]} waiting days, over {len(days)} logged days"] if days else [], "Not logged.")
    except ValueError:
        part("My time", ["check effort.md: a value isn't a whole number"])

    mine = [e for e in now["engagements"] if e["real"]]
    out.extend(["", f"As of {today_}"])
    part("Blocked", [f"{e['name']} ({e['stage']}): {e['blocker']}" for e in mine if e["blocker"] not in ("none", "unallocated")] + broken, "Nothing.")
    waits = [f"{e['name']} ({s}): {plain(w)}" for e in mine for s, w in e["waits"] if w.kind not in ("follow-up", "support")]
    waits += [f"ticket: {t}" for t in now["tickets"]] + [f"public draft {n}: {'blocked' if p else 'ready to approve'}" for n, p, _ in now["drafts"]]
    waits += [f"queue: {len(now['queue'])} unallocated candidate(s)"] if now["queue"] else []
    part("Waiting on me", waits, "Nothing.")
    pending = [(real_date(r["Due or trigger"]), f"{e}: {r['Action']} ({r['Owner']}, {r['Due or trigger']})") for e, rows in follow.items() for r in rows if not r["Evidence"]]
    part("Overdue", [x for d, x in sorted(p for p in pending if p[0]) if d < today_], "Nothing.")
    part("Due next", [x for d, x in sorted(p for p in pending if p[0]) if d >= today_], "Nothing with a date.")
    undated = sum(p[0] is None for p in pending)
    return "\n".join(out + ([f"{undated} open follow-up(s) without a date are left out."] if undated else [])) + "\n"


@page("/week")
def week_page(q):
    day = real_date(q.get("of", "")) or datetime.now().date()
    ask = f'<form method="get" action="/week">{field("Any day in the week", "of", "date", day)}<button>Show week</button></form>'
    return "Weekly summary", ask + section("Text to copy", f'<label for="week">Assembled from dated records</label><textarea id="week" rows="34" readonly>{h(week_text(day))}</textarea><p><button type="button" data-copy="week">Copy</button></p>',
                                           "Internal. Nothing is saved or sent, and it isn't cleared for public/. Examples and undated records are left out.")


# ---------- Run agents ----------

AGENTS = SimpleNamespace(run=None)
LOGIN = "Log in with: claude auth login"


class Run:
    """One headless orchestrator run. Its output lives here, in memory, and nowhere else."""

    def __init__(self, name, command):
        self.name, self.lines, self.started, self.ended = name, [], time.time(), None
        self.stopped, self.seen, self.result, self.failed = False, False, "", False
        # its own process group, so Ctrl+C in the terminal reaches this page first and can warn
        apart = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
        self.process = subprocess.Popen(command, cwd=fde.ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        encoding="utf-8", errors="replace", **apart)
        self.reader = threading.Thread(target=self.follow, daemon=True)
        self.reader.start()

    @property
    def active(self):
        return self.ended is None

    def elapsed(self):
        seconds = int((self.ended or time.time()) - self.started)
        return f"{seconds // 60}:{seconds % 60:02d}"

    def follow(self):
        try:
            for line in self.process.stdout:
                try:
                    said = self.progress(line.strip())
                except Exception:  # an unknown shape must not end the tracking while the process lives on
                    said = [line.strip()]
                self.lines += [visible(text)[:2000] for text in said if text]
            self.failed = self.process.wait() != 0 or self.failed
        finally:
            self.process.stdout.close()
            self.ended = time.time()

    def progress(self, line):
        """Readable lines from one line of Claude Code's stream."""
        try:
            event = json.loads(line)
            kind, message = event.get("type"), event.get("message")
            # system notes carry plain text; a refusal also arrives as a tool result
            parts = message.get("content", []) if isinstance(message, dict) else []
        except (ValueError, AttributeError):
            return [line]
        if kind == "result":
            self.result, self.failed = str(event.get("result") or event.get("subtype") or ""), bool(event.get("is_error"))
            return []
        out = []
        for part in parts if isinstance(parts, list) else []:
            if part.get("type") == "text" and kind == "assistant":
                out.append(part["text"])
            elif part.get("type") == "tool_use":
                args = part.get("input", {})
                what = next((str(args[k]) for k in ("description", "command", "file_path", "pattern", "prompt") if args.get(k)), "")
                out.append(f"{part.get('name')}: {' '.join(what.split())[:200]}")
            elif part.get("type") == "tool_result" and part.get("is_error"):
                out.append(f"  refused or failed: {' '.join(str(part.get('content')).split())[:300]}")
        return out

    def stop(self):
        """End this run's process and its children, nothing else."""
        if not self.active:
            return
        self.stopped = True
        if os.name == "nt":
            # shortcut: taskkill follows parent links, so a child whose own parent already ended is missed; use a job object if that ever shows up
            subprocess.run(["taskkill", "/PID", str(self.process.pid), "/T", "/F"], capture_output=True)
        else:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(self.process.pid, signal.SIGTERM)
                with contextlib.suppress(subprocess.TimeoutExpired):
                    self.process.wait(5)
                os.killpg(self.process.pid, signal.SIGKILL)
        self.reader.join(10)


@action("/run")
def run_agents(f):
    eng = fde.engagement(f.get("eng", ""))
    if AGENTS.run and AGENTS.run.active:
        raise Stop(f"One run at a time. The agents are still working on {AGENTS.run.name}.")
    command = fde.agents_command([eng.name])
    if not command:
        raise Stop(f"The claude command wasn't found. Install Claude Code (https://claude.com/claude-code), open a new terminal and start python gui.py again. {LOGIN}")
    AGENTS.run = Run(eng.name, command[:-1] + ["--output-format", "stream-json", "--verbose", "--no-session-persistence", command[-1]])
    return "", "/run"


@action("/stop")
def stop_agents(f):
    if AGENTS.run:
        AGENTS.run.stop()
    return "", "/run"


@page("/run")
def run_page(q):
    run = AGENTS.run
    if not run:
        return "Agents", "<p>No run since this page was started.</p>"
    log = f'<pre class="log" id="log" tabindex="0" aria-label="Progress">{h(chr(10).join(run.lines))}</pre>'
    if run.active:
        return f"Agents on {run.name}", (f'<div data-live="{len(run.lines)}"><p>Working for <span id="elapsed">{run.elapsed()}</span>. The rest of the page stays usable; {h(run.name)} can\'t be changed until they finish.</p>'
                                         + form("/stop", "/run", "", "Stop") + section("Progress", log, "Kept in memory only.") + "</div>")
    run.seen = True
    return f"Agents on {run.name}", outcome(run) + section("What they did", log, f"Took {run.elapsed()}. Kept in memory only.")


def outcome(run):
    """Which of the possible endings this was."""
    now = next((e for e in fde.survey()["engagements"] if e["name"] == run.name), None)
    open_ = f"<p>{link('Open ' + run.name, '/engagement', 'button', name=run.name)}</p>"
    if run.stopped:
        return section("Stopped", f"<p>You stopped the run. Files the agents had finished are kept.</p>{open_}")
    if run.failed:
        why = run.result or "\n".join(run.lines[-5:]) or "claude ended without saying why"
        fix = f"<p>{h(LOGIN)}</p>" if re.search(r"log ?in|logged in|authenticat|api key", why, re.I) else ""
        return section("Failed", f"<pre>{h(why)}</pre>{fix}{open_}")
    said = markdown(run.result)
    if any("has not been trusted" in line for line in run.lines):
        said += "<p>Claude Code doesn't trust this folder yet, so it ignored the workspace's allowed commands. Open Claude Code here once, accept the trust prompt, then run again.</p>"
    if now["blocker"] not in ("none", "unallocated"):
        said += f"<p>Still open for the agents: {inline(now['blocker'])}</p>"
    if now["waits"]:
        return section("Waiting on you", said + open_) + needs([now])
    if now["stage"] in ("finished", "stopped") and now["blocker"] == "none":
        return section("Finished", said + open_)
    return section("Ended with work left", f"{said}<p>Next: {inline(plain(now['next']))}</p>{open_}")


# ---------- layout ----------

CSS = """
:root{color-scheme:light dark;--bg:#fbfbfa;--card:#fff;--ink:#1d1f21;--soft:#5c6166;--line:#dfe1e0;--accent:#1f5f8b;--on:#fff;--warn:#8a3b12;--warnbg:#fdf3ec;--okbg:#edf5f0}
@media(prefers-color-scheme:dark){:root{--bg:#16181a;--card:#1d2023;--ink:#e6e7e8;--soft:#a3a9af;--line:#33383c;--accent:#8cc0e4;--on:#10202c;--warn:#f0b08c;--warnbg:#2e221b;--okbg:#1b2a22}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
a{color:var(--accent)}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.skip{position:absolute;left:-99em}.skip:focus{left:1em;top:.5em;background:var(--card);padding:.4em}
nav{display:flex;flex-wrap:wrap;gap:.3em 1.2em;align-items:center;padding:.7em max(1em,calc((100% - 70em)/2));border-bottom:1px solid var(--line);background:var(--card)}
nav a{text-decoration:none;color:var(--soft);padding:.2em 0}nav a[aria-current]{color:var(--ink);font-weight:600;border-bottom:2px solid var(--accent)}
nav .end{margin-left:auto;display:flex;gap:.6em;align-items:center}
main{max-width:72em;margin:0 auto;padding:1em}
h1{font-size:1.4em;margin:.3em 0 .6em}h2{font-size:1.05em;margin:0 0 .4em}h3{font-size:.95em;margin:.9em 0 .2em}
h4,h5,h6{font-size:.95em;margin:1em 0 .2em}
section,.doc{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.9em 1.1em;margin:0 0 1em;overflow-wrap:anywhere}
.doc header{border-bottom:1px solid var(--line);margin-bottom:.8em}.doc p,.doc li{max-width:75ch;white-space:pre-line}
.examples{border-top:2px dashed var(--line);margin-top:2em;padding-top:1em}
small,.note,.addr{color:var(--soft)}.note{margin:.1em 0 .6em}.calm{font-size:1.1em;padding:1em 0}
.row{display:flex;gap:1em;justify-content:space-between;padding:.45em 0;border-top:1px solid var(--line)}h3+.row{border-top:0}
.row>:first-child{flex:1;min-width:0}.do{flex:none}
button,.button{font:inherit;display:inline-block;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);padding:.25em .8em;cursor:pointer;text-decoration:none}
button:hover,.button:hover{border-color:var(--accent)}button.main,.button.main{background:var(--accent);border-color:var(--accent);color:var(--on)}
nav .button.main{color:var(--on)}
form{margin:.4em 0}form.inline{display:inline;margin:0}label{display:block;margin:.5em 0;font-weight:600}
label small{display:block;font-weight:400}
input,select,textarea{font:inherit;display:block;width:100%;max-width:46em;padding:.35em .5em;border:1px solid var(--soft);border-radius:5px;background:var(--bg);color:var(--ink)}
input[type=checkbox]{display:inline;width:auto;margin-right:.5em}input[type=number],input[type=date]{max-width:12em}textarea{min-height:4em}
.short{display:flex;flex-wrap:wrap;gap:0 1em}
summary{cursor:pointer;color:var(--accent)}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;margin:.4em 0}th,td{text-align:left;vertical-align:top;padding:.35em .6em;border-bottom:1px solid var(--line);overflow-wrap:break-word}
th{color:var(--soft);font-weight:600;font-size:.9em}.status{background:var(--card)}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:.6em .8em;margin:.5em 0;font:13px/1.5 ui-monospace,Consolas,monospace}
code{font:.9em ui-monospace,Consolas,monospace;background:var(--bg);border:1px solid var(--line);border-radius:4px;padding:0 .25em;overflow-wrap:anywhere}
.md{list-style:none;padding:0}.md li{padding-left:1em;text-indent:-.8em}.md li::before{content:"– "}
.md .in1{margin-left:1.4em}.md .in2{margin-left:2.8em}.md .in3{margin-left:4.2em}.md .in4{margin-left:5.6em}
.files{columns:22em;padding-left:1.2em;margin:.2em 0}
.stages{display:flex;flex-wrap:wrap;gap:.3em;list-style:none;padding:0;margin:0 0 .8em}.stages li{flex:1;min-width:6.2em;border:1px solid var(--line);border-radius:6px;padding:.3em .5em;font-size:.9em}
.stages small{display:block}.stages .now{border:2px solid var(--accent);font-weight:600}.stages .done{background:var(--okbg)}.stages .skipped{border-style:dashed;color:var(--soft)}
.flash,.stop{border-radius:8px;padding:.7em 1em;margin:0 0 1em;white-space:pre-wrap;overflow-wrap:anywhere}.flash{background:var(--okbg)}.stop{background:var(--warnbg);border:1px solid var(--warn)}
.facts{display:grid;grid-template-columns:max-content 1fr;gap:.2em 1em;margin:0}.facts dt{color:var(--soft)}.facts dd{margin:0;overflow-wrap:anywhere}
.log{max-height:28em;overflow:auto}
"""
JS = """
document.addEventListener("click", e => {
  const box = document.getElementById(e.target.dataset.copy || "");
  if (box) navigator.clipboard.writeText(box.value).then(() => { e.target.textContent = "Copied"; });
});
const live = document.querySelector("[data-live]");
async function tick() {
  try {
    const now = await (await fetch("/live?from=" + live.dataset.live)).json(), log = document.getElementById("log");
    if (now.ended) return location.reload();
    const atEnd = log.scrollTop + log.clientHeight >= log.scrollHeight - 5;
    log.append(now.lines.map(l => "\\n" + l).join(""));
    if (atEnd) log.scrollTop = log.scrollHeight;
    live.dataset.live = now.count;
    document.getElementById("elapsed").textContent = now.elapsed;
  } catch { document.getElementById("elapsed").textContent = "an unknown time; python gui.py isn't answering"; }
  setTimeout(tick, 1000);
}
if (live) tick();
"""


def layout(title, body, path, notice="", bad=False):
    nav = "".join(f'<a href="{p}"{" aria-current=page" if p == path else ""}>{n}</a>' for p, n in NAV if p in GET)
    if "/new" in GET:
        nav += f'<span class="end">{link("New engagement", "/new", "button main")}</span>'
    said = f'<div class="{"stop" if bad else "flash"}" role="{"alert" if bad else "status"}">{notice}</div>' if notice else ""
    nonce = secrets.token_urlsafe(12)
    return nonce, (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                   f'<link rel="icon" href="data:,"><title>{h(title)} · FDE</title><style nonce="{nonce}">{CSS}</style></head><body>'
                   f'<a class="skip" href="#main">Skip to content</a><nav aria-label="Main">{nav}</nav>'
                   f'<main id="main">{said}{banners(path)}<h1>{h(title)}</h1>{body}</main><script nonce="{nonce}">{JS}</script></body></html>')


def banners(path):
    run = AGENTS.run
    if run and path != "/run" and (run.active or not run.seen):
        return f'<div class="flash" role="status">The agents {"are working" if run.active else "ended their run"} on {h(run.name)}. {link("Show progress" if run.active else "Show result", "/run")}</div>'
    if not (run and run.active) and (fde.ROOT / ".fde-transition").is_dir():
        return ('<div class="stop" role="alert">A leftover <code>.fde-transition</code> directory is blocking changes of stage. '
                'Check that no command is running, then remove the empty directory yourself. This page never removes it.</div>')
    return ""


# ---------- server ----------

class Handler(BaseHTTPRequestHandler):
    timeout = 60

    def do_GET(self):
        self.answer(self.show)

    def do_POST(self):
        self.answer(self.change)

    def answer(self, step):
        with self.server.one_at_a_time, contextlib.redirect_stdout(io.StringIO()):  # fde.py prints for the terminal
            step()

    def query(self):
        parts = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(parts.query, max_num_fields=20))
        q.pop("typed", None)  # only a refused form may fill this in
        return parts.path, q

    def allowed(self, post=False):
        """Only this browser, on this page's own address."""
        here = f"127.0.0.1:{self.server.server_port}"
        origin = self.headers.get("Origin")
        if self.headers.get("Host") != here or ((post or origin) and origin != f"http://{here}"):
            return self.refuse("This request didn't come from the page itself.")
        # other programs on 127.0.0.1 share the cookie jar, so only the exact name is read
        sent = dict(c.strip().partition("=")[::2] for c in self.headers.get("Cookie", "").split(";")).get(self.server.cookie, "")
        if not hmac.compare_digest(sent.encode(), self.server.token.encode()):
            return self.refuse("This page is locked. Use the tab that python gui.py opened, or start it again.")
        return True

    def refuse(self, why):
        self.send(403, layout("Not allowed", f"<p>{h(why)}</p>", None))
        return False

    def show(self):
        path, q = self.query()
        if path == "/" and "code" in q and self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}":
            code, self.server.code = self.server.code, None  # one try, right or wrong
            if code and hmac.compare_digest(q["code"].encode(), code.encode()):
                return self.go("/", cookie=f"{self.server.cookie}={self.server.token}; HttpOnly; SameSite=Strict; Path=/")
            return self.refuse("That opening address was already used. Start python gui.py again.")
        if not self.allowed():
            return
        if path == "/raw":
            return self.raw(q)
        if path == "/live":
            return self.live(q)
        said, self.server.said = self.server.said, ""
        self.render(path, q, h(said))

    def render(self, path, q, notice="", bad=False, code=200):
        try:
            if path not in GET:
                return self.send(404, layout("Not found", "<p>There is no such page.</p>", None))
            title, body = GET[path](q)
        except Stop as e:
            title, body, code = "Can't show this", f'<div class="stop">{h(e)}</div>', 404
        except Exception as e:  # a damaged file must not take the page down
            title, body, code = "Something is wrong with a file", f'<div class="stop">{h(type(e).__name__)}: {h(e)}</div>', 500
        self.send(code, layout(title, body, path, notice, bad))

    def live(self, q):
        """New progress lines since the last look."""
        run, start = AGENTS.run, q.get("from", "")
        lines = run.lines[int(start) if start.isdigit() else 0:] if run else []
        data = json.dumps(dict(ended=not (run and run.active), elapsed=run.elapsed() if run else "", lines=lines, count=int(start) + len(lines) if start.isdigit() else len(lines))).encode()
        self.headers_for(200, "application/json", len(data))
        self.wfile.write(data)

    def raw(self, q):
        try:
            data = pick(fde.engagement(q.get("eng", "")), q.get("path", "")).read_bytes()
        except (Stop, OSError) as e:
            return self.send(404, layout("Can't open this", f"<p>{h(e)}</p>", None))
        name = urllib.parse.quote(q["path"].split("/")[-1])
        self.headers_for(200, "application/octet-stream", len(data), {"Content-Disposition": f"attachment; filename*=UTF-8''{name}"})
        self.wfile.write(data)

    def change(self):
        if not self.allowed(post=True):
            return
        path = self.query()[0]
        length = self.headers.get("Content-Length", "")
        if path not in POST or not length.isdigit() or int(length) > MAX_BODY:
            return self.send(404, layout("Not found", "<p>There is no such action.</p>", None))
        body = self.rfile.read(int(length)).decode("utf-8", "replace")
        f = {}
        try:
            f = {k: v.replace("\r\n", "\n") for k, v in urllib.parse.parse_qsl(body, keep_blank_values=True, max_num_fields=3000)}
            if not f.get("key") or f["key"] in self.server.used:
                raise Stop("This form was already sent once. Look at the result before trying again.")
            self.server.used.add(f["key"])
            for name in (f.get("eng"), f.get("after")):
                if name and busy(name):
                    raise Stop(busy(name))
            self.server.said, where = POST[path](f)
            return self.go(where)
        except Exception as e:  # shown word for word and never retried
            keep = {} if isinstance(e, Changed) else {"typed": f}
            why = str(e) if isinstance(e, Stop) else f"{type(e).__name__}: {e}. Check what was recorded before trying again."
        back = urllib.parse.urlsplit(f.get("back", "/"))
        typed = "".join(f"\n\nYou wrote: {f[k]}" for k in ("said", "evidence", *(["team", "sponsor", "task", "wrong", "text"] if not keep else [])) if f.get(k))
        typed += "" if keep else "".join(f"\n{' | '.join(r)}" for r in read_counts(f))
        self.render(back.path, {**dict(urllib.parse.parse_qsl(back.query)), **keep}, h(why + typed), bad=True, code=409)

    def go(self, where, cookie=None):
        self.headers_for(303, "text/plain", 0, {"Location": where, **({"Set-Cookie": cookie} if cookie else {})})

    def send(self, code, made):
        nonce, text = made
        data = text.encode("utf-8", "replace")
        self.headers_for(code, "text/html; charset=utf-8", len(data), nonce=nonce)
        self.wfile.write(data)

    def headers_for(self, code, kind, length, extra=(), nonce="none"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Content-Security-Policy", f"default-src 'none'; img-src data:; style-src 'nonce-{nonce}'; script-src 'nonce-{nonce}'; "
                                                    "connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        for name, value in dict(extra).items():
            self.send_header(name, value)
        self.end_headers()

    def log_message(self, *args):
        """Nothing is logged: the first address holds the one-time code."""


class Server(ThreadingHTTPServer):
    """Threads only so an idle browser connection can't block the next one. The lock keeps it to one request at a time."""
    daemon_threads = True
    allow_reuse_address = False  # on Windows, reuse would let another program take over the port

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.one_at_a_time = threading.Lock()
        self.token, self.code = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        self.cookie = f"fde_{self.server_port}"  # cookies ignore ports, so the name carries it
        self.said, self.used = "", set()

    def handle_error(self, request, client_address):
        """A browser hanging up early is not news."""


def main():
    server = Server()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if not webbrowser.open(f"http://127.0.0.1:{server.server_port}/?code={server.code}"):
        print("No browser could be opened. Set a default browser, then run python gui.py again.", file=sys.stderr)
        return 1
    print("The FDE page is open in your browser. Press Ctrl+C here to quit.")
    for name in ("SIGTERM", "SIGHUP", "SIGBREAK"):  # closing the terminal must stop a run too
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), lambda *_: sys.exit(1))
    warned = False
    try:
        while True:
            try:
                time.sleep(0.5)
            except KeyboardInterrupt:
                if warned or not (AGENTS.run and AGENTS.run.active):
                    break
                warned = True
                print(f"The agents are still working on {AGENTS.run.name}. Press Ctrl+C again to stop them and quit.")
    finally:
        if AGENTS.run:
            AGENTS.run.stop()
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
