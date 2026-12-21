# Path: recon & info leak ("there's nothing to attack")

Use when: the page has nothing to inject into, the card says recon/infoleak, or CWEs 200/209/497/538/548.
Order = cheapest first. **Every step: grep the output for `flag{` and write any secret/hostname/path in `loot.md`.**

## 1. Source of the page you already have
```bash
curl -s $T/ | grep -oE '<!--.*?-->|TODO.*|/[a-zA-Z0-9_/.-]+\.(js|php|bak|txt|zip|sql)'
for j in $(curl -s $T/ | grep -oE 'src="[^"]+\.js"' | cut -d'"' -f2); do curl -s "$T/$j" | grep -iE 'flag|api|key|secret|token|admin|/[a-z_]+/'; done
```
| You see | Go |
|---|---|
| `flag{` in a comment | done (leak9) |
| a path / route / id in a comment or JS | open it → back to the top of this step with the new page |
| API keys, tokens, hard-coded creds | [next.md](next.md#credentials--a-secret) |
| nothing | §2 |

Notes: [source-comments](../02-info-leak/source-comments.md), [js-secrets](../02-info-leak/js-secrets.md)

## 2. robots.txt / sitemap.xml
```bash
curl -s $T/robots.txt; curl -s $T/sitemap.xml
python scripts/recon/robots_follow.py $T          # opens every listed path
# curl only: status of every Disallow/Allow path
for p in $(curl -s $T/robots.txt | awk -F': ' '/^(Dis)?[Aa]llow/{print $2}'); do echo "$(curl -s -o /dev/null -w '%{http_code}' "$T$p") $p"; done
```
| You see | Go |
|---|---|
| `Disallow: /x` | open **each** path, with and without trailing `/` (leak8) |
| `/x/` gives `Index of` | §3 |
| `/x` gives 403 | §6 |
| 404 / no robots | §3 |

## 3. Directory listings
```bash
for d in static public uploads files backup backups export exports old tmp data logs assets; do
  printf '%-10s %s\n' $d "$(curl -s -o /dev/null -w '%{http_code} %{size_download}' $T/$d/)"; done
```
| You see | Go |
|---|---|
| `Index of /x/` | `python scripts/recon/dirlist_grab.py $T/x/ --save loot/`, or `wget -r -np -nH -R 'index.html*' -P loot/ $T/x/` → read **every** file (leak3, auth12) |
| archive (`.tar.gz`, `.zip`) | `tar -xvzf` / `unzip` → `ls -la` (**dotfiles!** `.env`, `.bash_history`, `.git`) → [next.md](next.md#a-file-with-secrets--an-archive) (mt1) |
| `.sql` / `.sql.bak` dump | grep passwords → base64? hash? → [credential-storage](../03-auth/credential-storage.md) (auth12) |
| 403 on the dir | listing off but files exist → §5 fuzz inside it |
| 404 everywhere | §4 |

Note: [directory-listing](../02-info-leak/directory-listing.md)

## 4. Known leak files
```bash
for p in .git/HEAD .env .env.bak config.py.bak app.py.bak index.php.bak .DS_Store backup.zip \
         debug debug/env env status health metrics server-status phpinfo.php actuator/env crash; do
  printf '%-18s %s\n' $p "$(curl -s -o /dev/null -w '%{http_code} %{size_download}' $T/$p)"; done
```
**Same size as the home page = catch-all route, not a file.** Ignore those.

| You see | Go |
|---|---|
| `.git/HEAD` → `ref: refs/heads/…` | [exposed-git](../02-info-leak/exposed-git.md): `git-dumper` → `git log -p` (secrets in **old commits** / commit messages) (leak4) |
| `.bak` / `~` / `.swp` → source code | read it: secrets → [next.md](next.md#credentials--a-secret); sinks (`execute`, `system`, `open`) → that path (leak1) |
| `/debug`, `/env`, `/status` → env vars / config / hostnames | grep flag (leak2); `SECRET_KEY` → [next.md](next.md#a-framework-secret-key); hostnames/ports → [network](network.md) / §7 |
| `/crash` or a 500 | §5 |
| nothing | §5 |

Notes: [backup-files](../02-info-leak/backup-files.md), [debug-endpoints](../02-info-leak/debug-endpoints.md)

## 5. Fuzz paths, then make it crash
```bash
ffuf -u $T/FUZZ -w wordlists/web/aev-paths.txt -mc all -fc 404 -ac
ffuf -u $T/FUZZ -w wordlists/web/common.txt -e .bak,.old,.txt,.php,.zip,.sql -mc all -fc 404 -ac
python scripts/recon/backup_hunt.py $T /app.py /config.py /index.php      # backups of files you know exist
ffuf -u $T/app.pyFUZZ -w wordlists/web/backup-suffixes.txt -mc 200       # same with ffuf (.bak, ~, .swp…)
```
| You see | Go |
|---|---|
| new path 200 | open it → back to §1 for that page |
| new path 401/403 | §6 |
| 301 to a dir | §3 on it |
| still nothing → provoke errors: `?id=abc`, `?id='`, missing params, huge value, `/x%00`, wrong method | traceback with code / paths / SQL → [verbose-errors](../02-info-leak/verbose-errors.md) (leak10); SQL text → [sqli](sqli.md) |
| the error **names** a header, path or switch (`Use debug/env with X-DL-Debug`) | that is the next step: `curl -si -b <cookie> -H 'X-DL-Debug: 1' $T/debug/env` (try `1`/`true`/`on`, nearby paths) → [debug-endpoints](../02-info-leak/debug-endpoints.md) (midterm [mt2](../challenges/midterm-2026/mt2-intranet/README.md)) |
| a Werkzeug debugger page | `/console` → PIN? → [debug-endpoints](../02-info-leak/debug-endpoints.md) |

## 6. A 403 / 401 page
| Try | If it works |
|---|---|
| `python scripts/recon/bypass_403.py $T/admin` (path tricks `/admin/`, `/ADMIN`, `//admin`, `/admin..;/`, methods, headers), or `ffuf -u $T/admin -X FUZZ -w wordlists/fuzz/http-methods.txt -mc all` + the curl loop in [forced-browsing](../04-access-control/forced-browsing.md) | → read the page |
| `-H 'Referer: $T/<the page that links it>'`, `-H 'X-Forwarded-For: 127.0.0.1'` | [trusted-headers](../03-auth/trusted-headers.md) (auth2) |
| 401 with `WWW-Authenticate: Basic` | [auth-login §1](auth-login.md#1-browser-popup-401-basic) |
| nothing works | it needs a login/role → [auth-login](auth-login.md) / [auth-escalate](auth-escalate.md) |

## 7. Other names / other ports
| Clue | Do |
|---|---|
| a hostname in a leak (`admin.<chall>`, `dev.`, `internal.`) | `curl -si -H 'Host: admin.<chall>.chal.deti' $T/` vs a junk name → different size = vhost → [vhosts](../01-recon/vhosts.md); then restart this path on it |
| a host:port in a leak, or the card says network | [network](network.md) |
| nothing else found | `nmap -p- --min-rate 3000 <host>` and `sudo nmap -sU --top-ports 50 <host>` → [network](network.md) |
| custom 404 page that **prints the path you asked for** | `/{{7*7}}` → 49? [ssti](ssti.md); `/<b>x` raw? [xss](xss.md) |

## 8. Known product
Footer/`generator` meta/headers say WordPress, Joomla, Drupal, phpMyAdmin, Tomcat, Jenkins…:
| You see | Go |
|---|---|
| version number | [06-cve-research](../00-start/06-cve-research.md) (`searchsploit <product> <version>`) |
| WordPress | [wordpress](../08-vuln-apps/wordpress.md) (`wpscan`, course chain `wordpress_wp2shell.py`) |
| DVWA / bWAPP / Juice Shop / Mutillidae | [08-vuln-apps](../08-vuln-apps/README.md) |
| admin login of the product | default creds → [default-creds](../03-auth/default-creds.md) |

## 9. Yes/no endpoints
An endpoint that answers only "found / not found" to a guess (`?prefix=`, `?check=`) →
`?prefix=flag{` vs `?prefix=zzz` differ? → [oracles](../02-info-leak/oracles.md):
`python scripts/leak/prefix_oracle.py "$T/oracle?prefix={}" --true-status 200` (leak7), or one char per
round with `ffuf -u "$T/oracle?prefix=flag{FUZZ" -w cs.txt -mc 200` ([oracles → standard tools](../02-info-leak/oracles.md#exploit-with-standard-tools)).

Still nothing after §1–9 → you missed an input: [crawling](../01-recon/crawling.md),
[parameter-discovery](../01-recon/parameter-discovery.md) (`?debug=1`, `?verbose=true`, `?admin=1`).
