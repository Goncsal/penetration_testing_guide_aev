#!/usr/bin/env python3
# leak7: the browser gets "yes" for ?prefix=flag{ but python-requests gets 403?
# This sends the SAME guess in several ways and shows which one gives 200.
# Usage: python3 diagnose.py [base_url]
import sys
import requests

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://leak7.chal.deti:8016"
URL = BASE + "/oracle"
GUESS = "flag{"
BROWSER_UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"

def show(name, r):
    print(f"{r.status_code}  {name:45} {r.request.method} {r.request.url}  body={r.text[:60]!r}")

s = requests.Session()
show("GET / (any cookie set?)", s.get(BASE + "/"))
print("    cookies:", s.cookies.get_dict())

# 1. what the original solve.py does: requests encodes { as %7B
show("GET params= (encoded %7B)", requests.get(URL, params={"prefix": GUESS}))
# 2. raw { in the URL, not encoded (what curl does)
r = requests.Request("GET", URL).prepare(); r.url = f"{URL}?prefix={GUESS}"
show("GET raw { in URL", requests.Session().send(r))
# 3. browser User-Agent (some challs block python-requests)
show("GET + browser User-Agent", requests.get(URL, params={"prefix": GUESS}, headers={"User-Agent": BROWSER_UA}))
# 4. with the cookies from the home page (session)
show("GET + session cookies", s.get(URL, params={"prefix": GUESS}))
# 5. form submitted as POST
show("POST form data", requests.post(URL, data={"prefix": GUESS}))
# 6. path style /oracle/<guess>
show("GET path /oracle/flag{", requests.get(f"{URL}/{GUESS}"))
# 7. control: empty prefix must be "yes" (prefix of everything)
show("control: empty prefix", requests.get(URL, params={"prefix": ""}))
show("control: wrong guess", requests.get(URL, params={"prefix": "zzz"}))
