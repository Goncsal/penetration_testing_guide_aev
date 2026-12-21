#!/usr/bin/env python3
"""PRACTICE REPLICA (guessed) of the midterm "OpsMonitor" pattern: stored Jinja2 SSTI behind an
incomplete blocklist (CWE-184) that is checked BEFORE the input is URL-decoded (CWE-179).
NOT the real challenge: the real blocklist is unknown. Use it to practise the method.

    pip install flask
    FLAG_FILE=/tmp/flag python mt4_noticeboard.py         # http://127.0.0.1:5004/
    (Windows: set FLAG_FILE=C:\\temp\\flag & python mt4_noticeboard.py)
"""
import os
import time
from urllib.parse import unquote

from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
FLAG_FILE = os.environ.get("FLAG_FILE", "/flag/flag")
BLOCKLIST = ["popen", "system", "subprocess", "import", "eval", "exec", "read", "open",
             "builtins", "flag", "cat ", "config", "\\x"]
NOTES = []

PAGE = """<!doctype html><title>Notice board</title>
<h1>Notice board</h1>
<form method=post action=/post><textarea name=message required></textarea><button>Post</button></form>
{% for n in notes %}<div class=note><small>NMESSAGE-{{ n.id }} · night desk</small><p>{{ n.body }}</p></div>{% endfor %}"""


def render_note(raw):
    low = raw.lower()
    if any(b in low for b in BLOCKLIST):            # validation on the raw text ...
        return "(render failed)"
    text = unquote(raw)                              # ... then decoding: CWE-179 early validation
    try:
        return render_template_string(text)          # user text IS the template: SSTI
    except Exception:
        return "(render failed)"


@app.get("/")
def index():
    return render_template_string(PAGE, notes=reversed(NOTES))


@app.post("/post")
def post():
    NOTES.append({"id": int(time.time() * 1000), "body": render_note(request.form.get("message", ""))})
    return redirect("/")


if __name__ == "__main__":
    if not os.path.exists(FLAG_FILE):
        print(f"[!] create {FLAG_FILE} with a test flag first (or set FLAG_FILE)")
    app.run(port=5004)
