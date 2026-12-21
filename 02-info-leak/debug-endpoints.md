# Debug / diagnostic routes

**Signs**: hint "back room", "the machine confesses"; dev frameworks; nothing linked.

Fuzz with the course list first (it contains these):
```bash
ffuf -u $T/FUZZ -w wordlists/web/aev-paths.txt -mc all -fc 404
```

| Path | What it gives |
|---|---|
| `/debug`, `/debug/env`, `/env`, `/environment`, `/_debug`, `/__debug__` | environment vars (flags, secrets) |
| `/diagnostics`, `/status`, `/health`, `/metrics`, `/info`, `/stats` | internals, **session ids**, logs |
| `/console` (Werkzeug) | Python console (PIN-protected; PIN leaks via `/proc` + LFI) |
| `/actuator/env`, `/actuator/heapdump`, `/actuator/mappings` (Spring) | env, memory dump, all routes |
| `/phpinfo.php`, `/info.php`, `/test.php` | full PHP config, env vars, paths |
| `/server-status`, `/server-info` (Apache) | live requests (URLs with tokens!) |
| `/.env`, `/config.json`, `/settings.json` | secrets |
| `/swagger`, `/api-docs`, `/graphql` (introspection) | every API route |
| `/admin`, `/manage`, `/internal`, `/staff`, `/ops` | admin panels → test auth |

Also try debug **parameters** on normal pages: `?debug=1`, `?debug=true`, `?test=1`, `?verbose=1`,
`?_debug=1` and headers `X-Debug: 1` → [parameter-discovery](../01-recon/parameter-discovery.md).

**Custom header named in an error**: a traceback or error page that says *"Use debug/env with
X-DL-Debug"* is telling you both the route and the gate. Send it (with your session):
`curl -si -b <cookie> -H 'X-DL-Debug: 1' $T/debug/env`, then `true`/`on`/`yes` and nearby paths
(`/debug`, `/env`, `/_debug/env`). Midterm [mt2](../challenges/midterm-2026/mt2-intranet/README.md).

Seen in: `leak2` (`/debug/env` dumps env with flag), `auth14` (`/diagnostics` lists stale session
ids → [session-hijack](../03-auth/session-hijack.md)).

## Why it happens
Developers add routes to inspect the app (`/debug/env`, `/diagnostics`, Werkzeug debugger,
`/actuator`) and they ship to production because nothing removes them or protects them.
```python
@app.get("/debug/env")                 # handy in dev, no auth, still there in prod
def env(): return dict(os.environ)     # FLAG / SECRET_KEY / DB_PASSWORD are env vars
```

## Fix
- Don't register debug routes in production builds (`if app.debug:`), `debug=False`.
- If needed in prod: authentication + allowlisted IPs; never dump env vars or sessions.

**Explain it (exam)**: "Active debug code left in production (CWE-489): the unauthenticated
`/debug/env` route dumps the environment, including the secret. Fix: remove/disable debug routes in
production."
