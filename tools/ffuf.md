# ffuf — Fuzz Faster U Fool

Replaces the word `FUZZ` anywhere in the request (URL, header, body, cookie) with each wordlist
entry and filters the responses. Install: `apt install ffuf` / `go install github.com/ffuf/ffuf/v2@latest`.

## The 6 flags that matter
| Flag | Meaning |
|---|---|
| `-u URL` | target; put `FUZZ` where words go |
| `-w list[:KEYWORD]` | wordlist (several with custom keywords: `-w users.txt:U -w pass.txt:P`) |
| `-mc` / `-fc` | match / filter status codes (`-mc all -fc 404`) |
| `-fs` / `-fw` / `-fl` | filter by size / words / lines (remove the "nothing found" page) |
| `-fr` / `-mr` | filter / match regex in the body (`-fr 'Invalid password'`, `-mr 'flag\{'`) |
| `-ac` | auto-calibrate: learns the "not found" response and filters it |

Others: `-X POST`, `-d 'a=FUZZ'`, `-H 'Cookie: x=y'`, `-b 'cookie'`, `-e .bak,.php` (extensions),
`-recursion -recursion-depth 2`, `-t 40` (threads; lower to 5–10 for fragile lab apps),
`-rate 50`, `-p 0.1` (delay), `-o out.json`, `-x http://127.0.0.1:8080` (through Burp),
`-mode clusterbomb|pitchfork` (multi-wordlist), `-c` colour, `-v` full URL.

## Fuzzing a POST body (login forms), step by step

The classic mistake (midterm [mt5](../challenges/midterm-2026/mt5-hr/README.md)): putting `FUZZ`
in the URL of a login that sends its fields in the **body** → no password is ever tried.

**1. See the real request.** Log in once with a wrong password, F12 → Network open, click the
`POST /login` request:
- **Headers** tab → the URL and the `Content-Type`.
- **Payload / Request** tab → the body, e.g. `username=admin&password=x`. These are the field names
  you must use (not always `username`/`password`).

**2. See what a failure looks like.**
```bash
curl -si -d 'username=admin&password=wrong' $T/login | head -20
curl -s -o /dev/null -w '%{http_code} %{size_download}\n' -d 'username=admin&password=wrong' $T/login
```
Write down the error text (`Invalid credentials`), the status (`200`) and the size. Success will
differ in one of them (often a `302` redirect).

**3. Build the command**: copy the body, put `FUZZ` where the guess goes.
```bash
ffuf -u $T/login -X POST -H 'Content-Type: application/x-www-form-urlencoded' \
     -d 'username=admin&password=FUZZ' -w pw.txt -fr 'Invalid'
```
| Part | Why |
|---|---|
| `-X POST` | it's a POST, not a GET |
| `-H 'Content-Type: application/x-www-form-urlencoded'` | **ffuf does not add it.** Without it the server sees an empty form: every try fails silently and you get zero results |
| `-d '…FUZZ…'` | the body from step 1, `FUZZ` where each wordlist line goes |
| `-fr 'Invalid'` | hide responses that contain the failure text. Or `-fs <size>` (hide that size) or `-mc 302` (show only redirects) |

The lines left in the output are the hits.

**4. Sanity check (30 s).** Run once with `-mc all` and no filter on a short list: every line should
show the same status/size as your wrong `curl` in step 2. Then add the filter back. If you know one
valid password (your own account), put it in the list: it must be the line that survives.

**Variants**
```bash
# usernames AND passwords (every user × every password)
ffuf -u $T/login -X POST -H 'Content-Type: application/x-www-form-urlencoded' \
     -d 'username=USER&password=PASS' -w users.txt:USER -w pw.txt:PASS -mode clusterbomb -fr 'Invalid'
# user:pass pairs from one combo list (line N of users with line N of passwords)
cut -d: -f1 combos.txt > u.txt; cut -d: -f2- combos.txt > p.txt
ffuf -u $T/login -X POST -H 'Content-Type: application/x-www-form-urlencoded' \
     -d 'username=USER&password=PASS' -w u.txt:USER -w p.txt:PASS -mode pitchfork -fr 'Invalid'
# JSON login (Payload tab shows {"username":…})
ffuf -u $T/api/login -X POST -H 'Content-Type: application/json' \
     -d '{"username":"admin","password":"FUZZ"}' -w pw.txt -fr 'Invalid'
# needs a session cookie (e.g. a 2FA step): add -b
ffuf -u $T/verify -X POST -H 'Content-Type: application/x-www-form-urlencoded' \
     -d 'code=FUZZ' -b 'sid=<cookie>' -w codes.txt -fr 'nvalid'
```
- Wordlist with `#` comment lines (like the ones handed out with challs)? `grep -v '^#' list.txt > pw.txt`.
- **CSRF token** in the form (hidden field that changes every load): ffuf can't refresh it → Burp
  Intruder with a session-handling macro, or `python scripts/auth/login_brute.py --csrf-field <name>`.
- **Burp shortcut**: right-click the login request → "Copy as curl command" gives the exact URL,
  headers and body; or save the raw request to `req.txt`, replace the password with `FUZZ`, and run
  `ffuf -request req.txt -request-proto http -w pw.txt -fr 'Invalid'` (keeps every header/cookie).
- Through Burp to watch what ffuf sends: add `-x http://127.0.0.1:8080`.

## Recipes for this course
```bash
# paths: course list first, then generic
ffuf -u $T/FUZZ -w wordlists/web/aev-paths.txt -mc all -fc 404
ffuf -u $T/FUZZ -w wordlists/web/common.txt -mc all -fc 404 -ac
# two-level paths (/x/y where /x alone is 404): two keywords, every combination (clusterbomb).
# size = |A| x |B| requests, so keep the first list small
ffuf -u $T/A/B -w wordlists/web/aev-paths.txt:A -w wordlists/web/common.txt:B -mc all -fc 404
# known first level: just fuzz under it
ffuf -u $T/debug/FUZZ -w wordlists/web/common.txt -mc all -fc 404
# files + extensions
ffuf -u $T/FUZZ -w wordlists/web/common.txt -e .bak,.old,.txt,.php,.py,.zip,.sql -mc 200 -ac
# backup of a known file
ffuf -u $T/static/config.pyFUZZ -w wordlists/web/backup-suffixes.txt -mc 200
# GET parameter names (filter baseline size)
ffuf -u "$T/api/users/1?FUZZ=true" -w wordlists/web/burp-parameter-names.txt -fs 123
# IDOR ids
seq 1 500 > /tmp/ids; ffuf -u $T/note/FUZZ -w /tmp/ids -b 'session=...' -mc 200
# login brute force (filter the failure message)
ffuf -u $T/login -X POST -H 'Content-Type: application/x-www-form-urlencoded' \
     -d 'username=admin&password=FUZZ' -w wordlists/passwords/top-1000.txt -fr 'Invalid'
# user enumeration
ffuf -u $T/login -X POST -H 'Content-Type: application/x-www-form-urlencoded' \
     -d 'user=FUZZ&password=x' -w wordlists/usernames/names.txt -fr 'No such user'
# user:pass both (clusterbomb)
ffuf -u $T/login -X POST -d 'u=U&p=P' -w users.txt:U -w pass.txt:P -fr 'Invalid' -H 'Content-Type: application/x-www-form-urlencoded'
# vhosts
ffuf -u $T/ -H 'Host: FUZZ.target.tld' -w wordlists/web/subdomains-top5000.txt -fs <default_size>
# header fuzz (IP-trust headers)
ffuf -u $T/admin -H 'FUZZ: 127.0.0.1' -w wordlists/web/ip-headers.txt -mc 200
# injection payload lists
ffuf -u "$T/view?file=FUZZ" -w wordlists/fuzz/lfi-jhaddix.txt -mr 'root:x:0:0'
ffuf -u "$T/?q=FUZZ" -w wordlists/xss/xss-payloads.txt -mr 'onerror'
```

## Tips
- Always check one bad request first (`curl -s -o /dev/null -w '%{http_code} %{size_download}'`)
  to know what to filter.
- Raw request from Burp: save to `req.txt` with `FUZZ` inside, `ffuf -request req.txt -request-proto http -w ...`.
- Many 200s of the same size = soft-404 → use `-fs` or `-ac`.
- Fuzz directories **with and without** a trailing slash (`$T/FUZZ` and `$T/FUZZ/`): some apps 404
  on `/public` and only answer `/public/` (leak3). Flask's `308` redirect is not in ffuf's default
  `-mc` either, so always pass `-mc all -fc 404`.
- `-recursion` only goes into directories it *found* (matched results). If `/debug` is 404 and
  filtered, it never recurses into it → use the two-keyword clusterbomb above instead.
