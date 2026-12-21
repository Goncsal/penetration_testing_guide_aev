# Paths — open a chall, follow one path top to bottom, get the flag

Every file here is a **decision tree**: numbered steps, each with *the probe to send* and a table
*"you see → go to"*. Branches go **simplest first**. Payload details live in the technique notes
(linked in each step); this folder only tells you **what to do next based on what you saw**.

```
paths/README.md (this page)
 │  0. read the card   →  1. what did they give you?  →  2. first look at the app
 ▼
one class path  ─►  confirm  ─►  exploit  ─►  flag?  ── no ──► next.md (what you have → next step)
```

## 0. Read the card (1 min)

Title, description, tags, difficulty, **CWEs**, handout files. The CWEs are the list of steps
([03-reading-hints](../00-start/03-reading-hints.md), [cwe-map](../challenges/cwe-map.md)).

| CWEs / tags say | Start at |
|---|---|
| 200, 209, 497, 538, 548, 530, 615, "recon", "infoleak" | [recon-leak](recon-leak.md) |
| 287, 307, 521, 1392, 204, 640, 384, 613, 598, 330, "auth" | [auth-login](auth-login.md) |
| 284, 285, 639, 862, 863, 915, 602, 565, 290 | [auth-escalate](auth-escalate.md) |
| 89, "sqli" | [sqli](sqli.md) |
| 78, 77, 88, 184 (+ shell feature), "inj" | [cmdi](cmdi.md) |
| 1336, 94, 95, 179 + 184 | [ssti](ssti.md) |
| 22, 23, 73, 98, 611, 918 | [file-read](file-read.md) |
| 434 | [upload](upload.md) |
| 502 | [deserialization](deserialization.md) |
| 79, 352, 942, "xss", "client-side" | [xss](xss.md) |
| 121, 134, 787, "pwn", a binary | [pwn](pwn.md) |
| udp, snmp, redis, "network" | [network](network.md) |

Several CWEs = a **chain**: do them in the order the story needs (leak → creds → service).

## 1. What did they give you?

| You got | Go to |
|---|---|
| A binary + `nc host port` | [pwn](pwn.md) |
| `host:port` that is **not** HTTP (`curl` hangs or prints garbage), or a UDP port | [network](network.md) |
| A URL | step 2 |
| Source code (handout, `.git`, backup) | read it first: grep `execute(`, `system(`, `popen`, `render_template_string`, `open(`, `pickle`, `eval`, `include` → the sink names the path |

## 2. First look at the URL (5 min, same every time)

```bash
export T=http://<chall>.chal.deti:<port>
curl -si $T/ | head -30                                  # status, Server, X-Powered-By, Set-Cookie
curl -s $T/ | grep -iE 'flag\{|<!--|href=|src=|action=|<form|<input'
python scripts/recon/quick_probe.py $T                   # robots, .git, .env, backups, debug, listing
ffuf -u $T/FUZZ -w wordlists/web/quickhits.txt -mc 200,301,302,401,403   # standard tool: same leak paths
nikto -h $T                                                              # + known misconfigs
```
Then click every link and submit every form once (Burp/F12 Network open).

| What the app shows you | Go to |
|---|---|
| `flag{` anywhere already | done → write it down |
| Anything from quick_probe (robots `Disallow`, `Index of`, `.git/HEAD`, `.bak`, `/debug`) | [recon-leak](recon-leak.md) |
| Login form or a 401 browser popup | [auth-login](auth-login.md) |
| You are logged in / have a cookie or token / see "admin only", 403 | [auth-escalate](auth-escalate.md) |
| URLs with ids: `/note/3`, `?id=5`, `/api/users/12` | [auth-escalate §IDOR](auth-escalate.md#4-objects-by-id-idor) and [sqli](sqli.md) (test both) |
| Search box, filter, sort, login, numeric id (backed by a DB) | [sqli](sqli.md) |
| Field that a **system tool** obviously uses (host/IP, ping, file/dir name, archive, convert) | [cmdi](cmdi.md) |
| Your text comes back rendered (greeting, header, card, template, notice, preview) | [ssti](ssti.md) first (`{{7*7}}`), then [xss](xss.md) |
| `?file=` `?page=` `?doc=` `?lang=` `?template=`, `/download/<name>` | [file-read](file-read.md) |
| Takes **XML** (import, SOAP, SVG, DOCX) | [file-read §XXE](file-read.md#b-xml-input-xxe) |
| Takes a **URL** (preview, fetch, webhook, "check link", image by URL) | [file-read §SSRF](file-read.md#c-url-input-ssrf) |
| File upload (avatar, attachment, plugin, theme) | [upload](upload.md) |
| A base64 blob in a cookie/field (`gASV`, `rO0AB`, `O:4:`, `YToy`) | [deserialization](deserialization.md) |
| "A bot / admin will visit / review / check your link" | [xss](xss.md) (and [auth-login §bot](auth-login.md#7-a-bot-logs-in-for-you)) |
| `/graphql`, GraphiQL, JSON `{"query":…}` | [graphql](../05-injection/graphql.md) → then sqli / IDOR on its arguments |
| A chatbot / AI assistant | [prompt-injection](../05-injection/prompt-injection.md) |
| Known product (WordPress, Joomla, phpMyAdmin, Tomcat, Jenkins, Grafana…) + version | [recon-leak §known app](recon-leak.md#8-known-product) |
| Shop / loans / transfers / quantities / coupons / multi-step wizard | [auth-escalate §logic](auth-escalate.md#6-business-logic) |
| **Nothing** to click, nothing to type into | [recon-leak](recon-leak.md) |
| Can't tell which interpreter | `python scripts/injection/probe.py "$T/x" --data 'p=FUZZ'` on each input → it names the class. By hand (Burp Repeater / curl), one at a time: `'` (SQL error) · `{{7*7}}` (49 = SSTI) · `;sleep 3` (slow = cmdi) · `../../../etc/passwd` (traversal) · `<b>zz` (bold = XSS) |

## 3. Every path ends the same way

- Got the flag → [07-writeup](../00-start/07-writeup.md) (collect requests/screens as you go).
- Got **something** but no flag (creds, a file read, RCE, a DB dump, a hash, a hostname, a secret
  key) → **[next.md](next.md)**: what you have → where it is used next. Exam challs are 2–4 of these.
- Stuck on one step for 25 min → write the last output in `loot.md`, rotate to another chall
  ([11-exam-strategy](../00-start/11-exam-strategy.md)).

## Paths, simplest → most complex

| Path | Typical steps | Course challs it covers |
|---|---|---|
| [recon-leak](recon-leak.md) | 1–3 | leak1–4, leak8–10, auth12, mt1 (first half) |
| [auth-login](auth-login.md) | 1–3 | auth1, auth5, auth6, auth10, auth11, auth13, sqli1, mt3 login |
| [auth-escalate](auth-escalate.md) | 1–2 | auth2–4, auth7–9, auth14, leak5–7, notes1 |
| [file-read](file-read.md) | 1–2 | mt9, inj4, inj9 |
| [cmdi](cmdi.md) | 1–4 | inj1, 2, 5, 7, 8, 10, 11, 13, 14, DVWA |
| [ssti](ssti.md) | 2–4 | inj3, inj6, mt4 |
| [sqli](sqli.md) | 3–6 | sqli1–8, mt3 |
| [upload](upload.md) · [deserialization](deserialization.md) | 2–3 | inj12, DVWA/bWAPP upload |
| [xss](xss.md) | 2–3 | xss1–3, bot challs |
| [network](network.md) | 2–3 | snmp1, mt1 (second half) |
| [pwn](pwn.md) | 3–4 | pwn1 |
| [next](next.md) | — | every chain (midterm style) |
