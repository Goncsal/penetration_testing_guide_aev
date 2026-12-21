# Next: I got something, but not the flag

Exam challs are **chains**: each step hands you a thing that is the key for the next step.
Find what you have below → do the rows in order. Write every item in `loot.md` with *"where could this be used?"*.

## Credentials / a secret
(password, API key, community string, token from `.env`, source, dump, history, JS)
| Do | Because |
|---|---|
| use it where the file says (`REDIS_PASSWORD` → Redis, `SNMP_RO_COMMUNITY` → SNMP, `DB_PASS` → DB) | [network](network.md) (mt1) |
| every web login of the chall, with every username you know | [auth-login](auth-login.md) |
| admin vhost / admin path named in the same file | [vhosts](../01-recon/vhosts.md) |
| SSH/FTP if open | [network §2](network.md#2-per-service) |
| as a JWT / cookie signing secret | [auth-escalate §1](auth-escalate.md#1-what-carries-your-identity-decode-before-you-touch) |
| fails now but was valid | regenerated per start → fetch the leak again |

## A file with secrets / an archive
`tar -xvzf x.tar.gz -C loot && ls -laR loot` (**dotfiles**). Then, per file:
| File | Read for |
|---|---|
| `.env`, `config.*`, `settings.py`, `wp-config.php` | passwords, `SECRET_KEY`, hostnames, ports → rows above |
| `.bash_history`, `*.sh`, cron | the **exact commands** the admin ran: hosts, ports, key names, tools → replay them (mt1) |
| source code | sinks (`execute`, `system`, `render_template_string`, `open`, `pickle`) → that path; hard-coded creds; hidden routes |
| `.git/` | `git log -p`, `git show <old commit>` → secrets removed later ([exposed-git](../02-info-leak/exposed-git.md)) |
| `.sql` dump | users + hashes → [§hash](#a-hash); flag rows |
`python scripts/lib/flaggrep.py loot/` (also finds base64/hex-encoded flags), or
`grep -raoE 'flag\{[^}]*\}' loot/` (plain) + `grep -rao 'ZmxhZ3[A-Za-z0-9+/=]*' loot/ | base64 -d` (base64 of `flag{`);
odd blobs → CyberChef "Magic".

## A framework secret key
(`SECRET_KEY`, `JWT_SECRET`, `session secret`, `APP_KEY`)
| Framework | Forge |
|---|---|
| Flask | `flask-unsign --sign -c "{'user':'admin','role':'admin'}" --secret '<key>'` ([flask-unsign](../tools/flask-unsign.md)) |
| JWT | `python scripts/auth/jwt_tool_lite.py sign <jwt> --secret '<key>' --set role=admin`, or `python jwt_tool.py <jwt> -S hs256 -p '<key>' -I -pc role -pv admin` / jwt.io ([jwt](../03-auth/jwt.md)) |
| signed pickle / itsdangerous blob | sign your pickle → RCE ([deserialization](deserialization.md)) |
| Express | sign `connect.sid` with the secret ([client-side-trust](../03-auth/client-side-trust.md#signed-framework-cookies)) |

## A hash
| Do | Note |
|---|---|
| identify: 32 hex MD5, 40 SHA1, 64 SHA256, `$2b$` bcrypt, `=` at the end → base64 (not a hash) | [credential-storage](../03-auth/credential-storage.md) |
| crack: `hashcat -m 0 h.txt wordlists/passwords/10k-most-common.txt` (100 SHA1, 1400 SHA256, 3200 bcrypt) | [hashcat-john](../tools/hashcat-john.md) |
| can't crack but you control a SQL row | forge a row with **your** hash ([auth-bypass](../06-sqli/auth-bypass.md)) |
| log in → role pages | [auth-escalate §7](auth-escalate.md#7-role-pages-still-empty) |

## File read
(LFI, XXE, SSRF `file://`, SQL `LOAD_FILE`)
| Read, in order | Why |
|---|---|
| `/flag/flag`, `/flag`, `/flag.txt`, `/home/*/flag*` | the usual place |
| `/proc/self/environ` | flag / secrets in env vars |
| `/proc/self/cmdline` → `/proc/self/cwd/<app.py>` | the app's source: where the flag is, secret key, DB path |
| `.env`, `config.py`, `/etc/passwd` (users), `~/.ssh/id_rsa`, `~/.bash_history` | creds → rows above |
| the SQLite DB file named in the source | download it, open locally |

## Command execution (RCE)
`cat /flag/flag` → not there → [find-the-flag](../11-post-exploitation/find-the-flag.md)
(`find / -name '*flag*' 2>/dev/null`, `env`, DB files, other users' homes) →
`Permission denied` → [privesc-basics](../11-post-exploitation/privesc-basics.md) (`sudo -l`, SUID, writable cron) →
need interactivity → [reverse-shells](../11-post-exploitation/reverse-shells.md) + [shell-upgrade](../11-post-exploitation/shell-upgrade.md).

## SQL access / a DB dump
Dump **all** tables in **all** schemas ([sqli §6](sqli.md#6-dump-everything-where-the-exam-was-lost)) →
no flag → hashes/roles ([§hash](#a-hash)) → file read/write from SQL ([sqli §7](sqli.md#7-data-dumped-no-flag)).

## A hostname / port / internal URL
| Clue | Do |
|---|---|
| `admin.<chall>`, `dev.`, `internal.` | `-H 'Host: …'` against the chall IP:port, and port 80 ([vhosts](../01-recon/vhosts.md)) → restart [recon-leak](recon-leak.md) on it |
| `host:port` of a service | [network](network.md) |
| `127.0.0.1:<port>` / internal-only URL | needs SSRF from the app ([file-read §C](file-read.md#c-url-input-ssrf)) or RCE |

## Someone else's session / cookie
Set it in the browser (F12 → Application → Cookies) or `-b 'sid=…'` → open **every** page as them
([session-hijack](../03-auth/session-hijack.md)). Admin now → [auth-escalate §7](auth-escalate.md#7-role-pages-still-empty).

## Logged in as admin, still no flag
Open every menu item and every API route from the JS; view-source each admin page; admin
features are new inputs (upload, template, settings, "run") → back to [README §2](README.md#2-first-look-at-the-url-5-min-same-every-time) on them.

## Flag still not found
[04-where-is-the-flag](../00-start/04-where-is-the-flag.md) · re-read the card's CWEs: which one
haven't you used yet? That's the missing step ([cwe-map](../challenges/cwe-map.md)).
