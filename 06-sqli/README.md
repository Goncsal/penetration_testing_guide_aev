# 06 — SQL injection (CWE-89)

> **Decision tree (probe → what you see → next):** [paths/sqli](../paths/sqli.md)

Every SQLi is the same 4 moves. Only **move 3** (how the data comes back to you) changes the
technique.

```
1. BREAK IT      send '  →  does the page change / error?                 detection.md
2. WHICH DB?     read the error, or test one function per DBMS            detection.md#2-which-dbms
3. HOW DO I SEE DATA?  ── pick ONE row of the table below ──
4. WALK THE SCHEMA     database → tables → columns → rows (same order every time)
```

## Move 3 — what you observe decides the technique

| You send `'` / a payload and… | Technique | Playbook |
|---|---|---|
| it's a **login form** | tautology / comment out the password check | [auth-bypass.md](auth-bypass.md) |
| the **query results are printed** on the page (list, table, detail view) | UNION | [union-based.md](union-based.md) |
| the **DB error text is printed** (`You have an error in your SQL syntax…`, `XPATH syntax error`, `invalid input syntax…`) | error-based | [error-based.md](error-based.md) |
| no data, no errors, but **true and false look different** (count, "found/not found", a row appears or not, different length/status) | boolean blind | [boolean-blind.md](boolean-blind.md) |
| **always the same page**, but `SLEEP(2)` makes it 2 s slower | time blind | [time-blind.md](time-blind.md) |
| input is **saved** (signup, guestbook, comment, profile) | INSERT/UPDATE shaping, then one of the above | [insert-update.md](insert-update.md) |
| the app **fetches/emails/uses** a value from the query | out-of-band | [out-of-band.md](out-of-band.md) |
| a **table/column name** comes from the request, or the app exports to files | identifier injection / `INTO OUTFILE` | [file-read-write.md](file-read-write.md) |
| the endpoint is **`/graphql`** (JSON `{"query": …}`) | enumerate the schema, then inject into its arguments | [../05-injection/graphql.md](../05-injection/graphql.md) |

Several rows can be true at once. Prefer them in this order (fastest first):
**UNION → error → boolean → time**.

## Move 4 — walk the schema (always this order)

```
current database ──► table names ──► column names of the interesting table ──► the rows
   database()          vault?            secret?                                flag{…}
```
Every playbook has this as numbered steps: **each step's output is the name you paste into the next
step**. Per-DBMS syntax: [dbms-cheatsheet.md](dbms-cheatsheet.md).

## Where the flag usually is
A table the UI never shows (`vault`, `secret(s)`, `flag(s)`, `config`, `keys`), a column of a row
you can't normally see (admin's `notice`), or a file on disk. Hint words like "back room",
"kept out", "behind the counter" = a hidden table.

## Automate (when you understand what it does)
`scripts/sqli/`: `sqli_probe.py` (detect) · `union_dump.py` · `error_extract.py` ·
`blind_bool.py` · `blind_time.py` — all take `{}` where the payload goes, `--post` / `--json` for
bodies, `-c` for cookies. **sqlmap on any input** (GET, path, POST forms, logins, JSON/GraphQL, cookies, headers): [tools/sqlmap.md](../tools/sqlmap.md).

Course map: sqli1 login bypass (SQLite) · sqli2 error-based `updatexml` (MariaDB) · sqli3 UNION 4
cols (SQLite) · sqli4 boolean/count + binary search (SQLite) · sqli5 boolean/marker row (SQLite) ·
sqli6 time-based in INSERT (MariaDB) · sqli7 UNION → app fetches URL (OOB, SQLite) · sqli8 table
name → `INTO OUTFILE` (MariaDB).
