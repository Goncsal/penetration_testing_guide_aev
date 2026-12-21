# Verbose errors & stack traces (CWE-209)

**Signs**: hint "make it stumble", "spill its insides"; 500 pages with code; DB errors shown.

## Make it crash
```bash
curl -s "$T/crash"; curl -s "$T/error"; curl -s "$T/500"
curl -s "$T/item?id='"            # quote → SQL error (also an SQLi signal!)
curl -s "$T/item?id[]=1"          # array where string expected (PHP/Express)
curl -s "$T/item?id=abc"          # string where int expected
curl -s "$T/%"  "$T/%00"          # bad encoding
curl -s -X POST $T/api -H 'Content-Type: application/json' -d '{bad json'
curl -s -X PUT $T/                # unexpected method
```
Fuzz all params with weird values: `wordlists/fuzz/special-chars.txt`.

## What to read in the trace
- **Secrets inline** (the flag, keys, connection strings) — `leak10`.
- File paths (`/app/app.py`) → backup hunting, LFI targets.
- Framework + version → [06-cve-research](../00-start/06-cve-research.md).
- **SQL query text** → shape your SQLi ([06-sqli](../06-sqli/README.md)).
- Werkzeug debugger traceback (interactive console if not PIN-locked).

## Response discrepancy (CWE-204)
Different error **text, status, length or timing** for different inputs = an oracle:
- login: "no such user" vs "wrong password" → [user-enumeration](../03-auth/user-enumeration.md)
- search count / row present / slower → [blind SQLi](../06-sqli/boolean-blind.md)
- prefix check → [oracles](oracles.md)

Seen in: `leak10` (`/crash` returns a traceback containing the flag), `sqli2` (DB error echoed).

## Why it happens
The app runs in debug mode or its error handler returns the exception to the user. Stack traces
show code, file paths, variable values, SQL queries and secrets.
```python
app.run(debug=True)                              # Werkzeug traceback (+ console) on every error
# or
except Exception as e: return traceback.format_exc(), 500
```

## Fix
- `debug=False` in production; a global error handler that logs the details server-side and returns
  a generic page with a reference id.
- Never put secrets in exception messages.

**Explain it (exam)**: "Error message containing sensitive information (CWE-209): forcing an error on
`/crash` returns the full traceback including the flag. Fix: disable debug, generic error pages,
server-side logging."
