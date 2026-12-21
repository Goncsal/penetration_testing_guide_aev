# Backup & editor leftovers

**Signs**: hint "dusty twin", "the second one"; you know a source/config filename (from errors,
listings, JS, `.git`); static dir serves files raw.

Editors and admins leave copies that the server serves as **plain text** (no execution):

| Pattern | Origin |
|---|---|
| `file.bak` `file.old` `file.orig` `file.save` `file.tmp` `file.copy` `file1` | manual copies |
| `file~` | emacs/gedit |
| `.file.swp` `.file.swo` | vim swap (use `vim -r` to recover) |
| `#file#` | emacs autosave |
| `file.zip` `file.tar.gz` `site.tar.gz` `backup.sql` `db.sql.bak` `dump.sql` | archives / DB dumps |
| `config.php.bak`, `settings.py.bak`, `.env.bak`, `web.config.old` | configs with secrets |

## Hunt
```bash
# suffix fuzz on a known file
ffuf -u $T/static/config.pyFUZZ -w wordlists/web/backup-suffixes.txt -mc 200
# all forms (suffix, .swp prefix, #file#) for several files at once
python scripts/recon/backup_hunt.py $T /static/config.py /app.py /index.php /config.php
# generic backup file names in each directory
ffuf -u $T/FUZZ -w wordlists/web/backup-files.txt -mc 200
```
Guess filenames from the stack: Flask → `app.py`, `config.py`, `settings.py`; PHP → `index.php`,
`config.php`, `wp-config.php`; Node → `server.js`, `app.js`, `.env`, `package.json`.

## Then
- Read secrets (DB creds, `SECRET_KEY` → forge Flask cookies with `flask-unsign`, JWT secret →
  [jwt](../03-auth/jwt.md), admin passwords → log in).
- `.sql` dumps: look for `INSERT INTO users` rows → crack/decode → [credential-storage](../03-auth/credential-storage.md).

Seen in: midterm `mt1` (`robots.txt` → `/backup/` listing → `site-backup-*.tar.gz` with `.env` + `.bash_history`
→ [playbook](../challenges/midterm-2026/mt1-perimeter/README.md)), `leak1` (`/static/config.py.bak`), `auth12` (`/export/cornerstone_staging.sql.bak`).

## You got an archive — what to do with what's inside
```bash
curl -sO $T/backup/site-backup.tar.gz && file site-backup.tar.gz
mkdir loot && tar -xvzf site-backup.tar.gz -C loot     # -v lists names; dotfiles are hidden from plain `ls`
ls -la loot; grep -rniE 'flag\{|pass|secret|key|token|community|redis|mysql|http' loot
```
| File | Read it as |
|---|---|
| `.env`, `config.*`, `settings.py` | credentials **and** hostnames/ports → try each on its service ([redis](../09-network/redis.md), [snmp](../09-network/snmp.md), DB, web login) |
| `.bash_history` | a **recipe**: every command the admin ran, with hosts, ports, passwords, key names, admin URLs — replay them one by one |
| `*.sql`, `*.db` | users/hashes, the flag itself (`grep -a flag`) |
| `.git/` | `git log -p` ([exposed-git](exposed-git.md)) |
| comments like "rebuilt per start so the password always matches the running redis" | the author is telling you the creds are **live** — use them |


Someone edits a file on the server and the editor/admin leaves a copy (`config.py.bak`,
`index.php~`, `.swp`, `db.sql.bak`) inside the **web root**. The server serves any file in that
folder, and for an unknown extension it sends the raw source instead of running it.
```bash
cp config.py static/config.py.bak      # "just a quick backup" → now public at /static/config.py.bak
```

## Fix
- Keep backups/dumps **outside** the web root; deploy from CI so nobody edits on the server.
- Deny by pattern in the web server (`location ~ (\.bak|~|\.swp|\.sql)$ { deny all; }`).
- Never keep secrets in source files: environment/secret manager.

**Explain it (exam)**: "Exposed backup file (CWE-530) in the web root: `/static/config.py.bak` is
served as plain text and reveals the secret. Fix: remove backups from served directories and deny
backup extensions."
