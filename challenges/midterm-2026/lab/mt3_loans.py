#!/usr/bin/env python3
"""PRACTICE REPLICA (guessed) of the midterm "Loans" pattern:
  - login with user enumeration ("Unknown user." vs "Bad password.")      CWE-204
  - login SQLi where the app fetches the row by NAME and checks the hash in Python, so
    `manager' -- -` still says "Bad password."  → forge a row with UNION      CWE-89
  - loan search: LIKE '%q%' with 4 columns printed → UNION dump              CWE-89
NOT the real challenge (that one is probably MySQL/MariaDB: information_schema worked).
This one is SQLite, so use sqlite_master instead of information_schema.

    pip install flask
    python mt3_loans.py          # http://127.0.0.1:5003/
"""
import hashlib
import os
import sqlite3

from flask import Flask, redirect, render_template_string, request, session

app = Flask(__name__)
app.secret_key = os.urandom(16)
FLAG = os.environ.get("FLAG", "flag{local_practice_loans}")
db = sqlite3.connect(":memory:", check_same_thread=False)
h = lambda p: hashlib.sha256(p.encode()).hexdigest()
db.executescript(f"""
CREATE TABLE employees (uid INTEGER, name TEXT, password_hash TEXT, role TEXT);
CREATE TABLE loans (id INTEGER, customer TEXT, branch TEXT, status TEXT);
CREATE TABLE notes (id INTEGER, author TEXT, body TEXT, visibility TEXT);
INSERT INTO employees VALUES (1,'manager','{h(os.urandom(8).hex())}','manager'),
                             (2,'director','{h(os.urandom(8).hex())}','director'),
                             (3,'teller','{h('teller2026')}','staff');
INSERT INTO loans VALUES (1,'Transportes Ribeiro & Filhos','Porto Hub','APPROVED'),
                         (2,'Marisqueira Atlantico Lda','Matosinhos','PENDING'),
                         (3,'Ceramica do Vale SA','Aveiro','DENIED');
INSERT INTO notes VALUES (1,'manager','Q4 review moved to Friday','staff'),
                         (2,'director','Board override code: {FLAG}','director');
""")

BASE = """<!doctype html><title>Loans</title><nav><a href=/search>Loan search</a> ·
<a href=/approvals>Approvals</a> · {{ session.get('user','') }} {{ session.get('role','') }}</nav>{{ body|safe }}"""
LOGIN = """<h1>Sign in to Loans</h1><p style=color:red>{{ msg }}</p><form method=post>
Account <input name=account> Password <input name=password type=password><button>Sign in</button></form>"""


def page(body, **kw):
    return render_template_string(BASE, body=render_template_string(body, **kw))


@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        q = f"SELECT uid, name, password_hash, role FROM employees WHERE name = '{request.form['account']}'"
        try:
            row = db.execute(q).fetchone()
        except sqlite3.Error:
            return page(LOGIN, msg="Something went wrong."), 500
        if not row:
            msg = "Unknown user."
        elif row[2] != h(request.form.get("password", "")):
            msg = "Bad password."
        else:
            session.update(user=row[1], role=row[3])
            return redirect("/search")
    return page(LOGIN, msg=msg)


@app.get("/")
def index():
    return redirect("/search" if "user" in session else "/login")


@app.get("/search")
def search():
    if "user" not in session:
        return redirect("/login")
    q = request.args.get("q", "")
    sql = f"SELECT id, customer, branch, status FROM loans WHERE customer LIKE '%{q}%'"
    try:
        rows = db.execute(sql).fetchall()
    except sqlite3.Error:
        return page("<h1>Loan search</h1><p>Search failed.</p>"), 500
    return page("""<h1>Loan search</h1><form><input name=q value="{{q}}"><button>Search</button></form>
<table>{% for r in rows %}<tr><td>{{r[0]}}</td><td>{{r[1]}}</td><td>{{r[2]}}</td><td>{{r[3]}}</td></tr>{% endfor %}</table>""",
                q=q, rows=rows)


@app.get("/approvals")
def approvals():
    role = session.get("role")
    if role not in ("manager", "director"):
        return page("<p>403 — managers only</p>"), 403
    notes = db.execute("SELECT author, body FROM notes WHERE visibility IN ('staff', ?)", (role,)).fetchall()
    return page("<h1>Approvals · {{role}}</h1>{% for a,b in notes %}<p><b>{{a}}</b>: {{b}}</p>{% endfor %}",
                role=role, notes=notes)


if __name__ == "__main__":
    app.run(port=5003)
