# Exam strategy (midterm / final)

Calibrated on the 2026 midterm ([challenges/midterm-2026](../challenges/midterm-2026/README.md)):
10 challs × 100 pts, one scenario, CWEs + difficulty + solve count shown, 0–6 solves each.
Every chall is a **chain** of 2–4 practice-level steps.

## Before the exam (have these ready, not discovered under pressure)
- `export T=…` habit, a `loot.md` file open, a screenshot tool (you write it up afterwards).
- Tested once at home: `curl -c/-b`, `ffuf`, `sqlmap`, `nmap -sU`, `snmpwalk`, and the repo
  scripts that replace missing tools: `redis_client.py`, `snmp_walk.py`, `union_dump.py --dump-all`,
  `ssti_filter_probe.py`, `charfilter_probe.py`.
- The practice replicas in [challenges/midterm-2026/lab](../challenges/midterm-2026/lab/README.md).

## First 15 minutes: triage all 10
For each chall: read title + description + **CWEs** + difficulty + solves, open the URL, run
`robots.txt` / `/flag` / view-source, and write one line: *likely class, first probe*.
Then order: **most solves / easiest first** (mt9 took 5 minutes and was the only flag of the
colleague who started with mt1).

## Timebox
- 25 minutes per chall, then **rotate** to the next and come back later with fresh eyes.
- A tool that doesn't cooperate for 10 minutes (e.g. `nc` to Redis) → switch tool (the repo has a
  pure-Python one) or switch chall. Don't sink the exam into one service.

## Read the CWEs as the list of steps
| CWEs on a chall | Read as |
|---|---|
| 548 + 538 + 200/497 + 284 | listing → secret file → system info/creds → a service that only checks that secret |
| 204 + 89 | enumeration oracle in a login + SQL injection (same form or nearby) |
| 1336 + 184 (+ 179) | SSTI + an incomplete blocklist (+ validated before decoding) |
| 22 + 73 | user controls the file name/path |
| 209 | an error page gives something: provoke errors on every input |
| 209 + 540 + 639 | creds in the HTML → the error names a debug switch → objects of other users (mt2) |
| 307 + 347 (+ 613) | a wordlist/2FA you can hammer + a signed token to read or forge (mt5, mt7) |
| 78 alone, no input field | the command runs without a parameter: Shellshock on a CGI (mt6) |
More: [03-reading-hints](03-reading-hints.md), [challenges/cwe-map](../challenges/cwe-map.md).

## The loop on each chall
1. Recon → [01-first-10-minutes](01-first-10-minutes.md).
2. Pick the class → [02-what-vuln-is-it](02-what-vuln-is-it.md).
3. **Confirm it** (baseline / break / repair) → [10-is-it-vulnerable](10-is-it-vulnerable.md).
4. Exploit with the technique note; when a payload "fails", find out **which piece** failed
   (filter vs. error vs. wrong context) before trying the next payload.
5. **Don't stop at enumeration**: once you have tables/columns/keys/files, dump **all** of them.
   Once you have credentials, try them **everywhere** (every service, vhost, login) — write each
   secret in `loot.md` with "where it could be used".
6. Flag not where expected → [04-where-is-the-flag](04-where-is-the-flag.md) (`/flag/flag`, env,
   another table, a role-only page, another DB/schema).

## Mistakes two students made on the real midterm (1/10 and 0/10)
- Had the secret, not the service: no `nmap -p-`, so no host/port for Redis (mt1, both).
- Didn't **read** what they had captured: the 2FA code was inside their own cookie (mt7).
- One payload everywhere (`; echo`) instead of the technique the target calls for (mt4, mt6).
- Ignored an error that named the next step (`X-DL-Debug`, mt2).
- Tool syntax under pressure: `ffuf` on the URL instead of the POST body (mt5) → test every tool at home.
- Guessed the DB catalog / table names instead of fingerprinting (mt3).
- Saw the 5-minute bug and moved on (mt9, mt8).
Full table: [challenges/midterm-2026 → Lições](../challenges/midterm-2026/README.md#lições-porque-é-que-dois-alunos-fizeram-110-e-010).

## While solving, collect for the write-up
URL, tags, CWEs, difficulty, the confirming probe + its response, each step's request/response
(screenshot or `curl -i`), the final payload, impact + CVSS 3.1 vector, fix.
Template: [07-writeup](07-writeup.md).
