#!/usr/bin/env python3
"""GraphQL recon: find the endpoint, dump the schema, guess fields, batch with aliases.

    python graphql_enum.py http://t:8080 --find                       # which path answers {__typename}
    python graphql_enum.py http://t:8080/graphql                      # introspection -> readable schema
    python graphql_enum.py http://t:8080/graphql --raw schema.json    # also save the full JSON
    python graphql_enum.py http://t:8080/graphql --suggest wordlists/web/graphql-fields.txt
    python graphql_enum.py http://t:8080/graphql --suggest words.txt --type User --base 'user(id:1)'
    python graphql_enum.py http://t:8080/graphql -q '{ flag }'
    python graphql_enum.py http://t:8080/graphql --aliases 'user(id:{i}){id username}' --range 1-50

Options: -c 'session=...' cookie, -H 'Authorization: Bearer x' (repeatable), --get (send as GET).
"""
import argparse
import json
import re
import sys

import requests

PATHS = ["graphql", "api/graphql", "graphql/v1", "v1/graphql", "api/v1/graphql", "gql", "query",
         "graphiql", "playground", "api", "graphql/console", "v2/graphql"]

INTROSPECTION = """query IntrospectionQuery { __schema {
  queryType { name } mutationType { name } subscriptionType { name }
  types { kind name
    fields(includeDeprecated: true) { name args { name type { ...T } defaultValue } type { ...T } }
    inputFields { name type { ...T } }
    enumValues(includeDeprecated: true) { name } } } }
fragment T on __Type { kind name ofType { kind name ofType { kind name ofType { kind name } } } }"""

SUGGEST = re.compile(r'Did you mean (.+?)\?')
QUOTED = re.compile(r'["\']([_A-Za-z][_0-9A-Za-z]*)["\']')          # graphql-js "x", graphql-core 'x'
# errors that prove the guessed field EXISTS (it just needs subfields or arguments)
EXISTS = re.compile(r'Field ["\']([_A-Za-z][_0-9A-Za-z]*)["\'] (?:of type|argument)')


def tname(t):
    """Turn a nested __Type into 'String!', '[User]' etc."""
    if t is None:
        return "?"
    if t["kind"] == "NON_NULL":
        return tname(t["ofType"]) + "!"
    if t["kind"] == "LIST":
        return "[" + tname(t["ofType"]) + "]"
    return t["name"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="endpoint (or base URL with --find)")
    ap.add_argument("--find", action="store_true", help="probe common paths under url")
    ap.add_argument("-q", "--query", help="run one raw query and print the JSON")
    ap.add_argument("--variables", help="JSON variables for -q")
    ap.add_argument("--raw", help="save the introspection JSON to this file")
    ap.add_argument("--all-types", action="store_true", help="also print built-in __ types")
    ap.add_argument("--suggest", help="wordlist: guess field names via 'Did you mean' errors")
    ap.add_argument("--type", default="Query", help="with --suggest: type name, for display only")
    ap.add_argument("--base", help="with --suggest: field to look inside, e.g. 'user(id:1)'")
    ap.add_argument("--aliases", help="template with {i}, e.g. 'user(id:{i}){id username}'")
    ap.add_argument("--range", default="1-20", help="with --aliases: a-b")
    ap.add_argument("--mutation", action="store_true", help="with --aliases: send as mutation")
    ap.add_argument("--get", action="store_true", help="send as GET ?query=")
    ap.add_argument("-c", "--cookie")
    ap.add_argument("-H", "--header", action="append", default=[])
    a = ap.parse_args()

    s = requests.Session()
    if a.cookie:
        s.headers["Cookie"] = a.cookie
    for h in a.header:
        k, _, v = h.partition(":")
        s.headers[k.strip()] = v.strip()

    def gql(url, query, variables=None):
        if a.get:
            p = {"query": query}
            if variables:
                p["variables"] = json.dumps(variables)
            r = s.get(url, params=p, timeout=20)
        else:
            body = {"query": query}
            if variables:
                body["variables"] = variables
            r = s.post(url, json=body, timeout=20)
        try:
            return r.status_code, r.json()
        except ValueError:
            return r.status_code, {"_text": r.text[:300]}

    if a.find:
        base = a.url.rstrip("/")
        found = False
        for p in PATHS:
            try:
                st, j = gql(f"{base}/{p}", "{__typename}")
            except requests.RequestException as e:
                print(f"{p:18} ERR {e.__class__.__name__}")
                continue
            ok = isinstance(j, dict) and ("data" in j or "errors" in j)
            print(f"{p:18} {st} {'<-- GraphQL' if ok else ''} {json.dumps(j)[:90]}")
            found |= ok
        if not found:
            print("[!] nothing answered like GraphQL; grep the site's JS for 'graphql'")
        return

    if a.query:
        st, j = gql(a.url, a.query, json.loads(a.variables) if a.variables else None)
        print(st, json.dumps(j, indent=2))
        return

    if a.aliases:
        lo, hi = (int(x) for x in a.range.split("-"))
        parts = [f"a{i}:{a.aliases.replace('{i}', str(i))}" for i in range(lo, hi + 1)]
        q = ("mutation " if a.mutation else "") + "{ " + " ".join(parts) + " }"
        st, j = gql(a.url, q)
        for k, v in (j.get("data") or {}).items():
            print(k, json.dumps(v))
        for e in j.get("errors", []):
            print("[error]", e.get("message"))
        hits = re.findall(r"flag\{[^}]*\}", json.dumps(j))
        for f in hits:
            print("[FLAG]", f)
        return

    if a.suggest:
        words = [w.strip() for w in open(a.suggest, encoding="utf-8", errors="ignore") if w.strip()]
        known = set()
        for w in words:
            q = "{ " + (f"{a.base} {{ {w} }}" if a.base else w) + " }"
            st, j = gql(a.url, q)
            for e in j.get("errors", []):
                msg = e.get("message", "")
                m = SUGGEST.search(msg)
                if m:
                    known.update(QUOTED.findall(m.group(1)))
                known.update(EXISTS.findall(msg))
            if "errors" not in j and "data" in j:
                known.add(w)           # the guess itself was a real field
        print(f"[+] fields found on {a.base or a.type}:")
        for k in sorted(known):
            print("   ", k)
        return

    st, j = gql(a.url, INTROSPECTION)
    schema = (j.get("data") or {}).get("__schema") if isinstance(j, dict) else None
    if not schema:
        msg = json.dumps(j)[:300]
        sys.exit(f"[!] introspection failed ({st}): {msg}\n"
                 f"    -> try --suggest wordlists/web/graphql-fields.txt, or --get")
    if a.raw:
        with open(a.raw, "w", encoding="utf-8") as f:
            json.dump(j, f, indent=1)
        print(f"[i] saved {a.raw}")
    roots = {(schema.get(k) or {}).get("name"): k for k in ("queryType", "mutationType", "subscriptionType")}
    types = schema["types"]
    # roots first (what you can call), then object types (what you can ask for), then inputs/enums
    order = sorted(types, key=lambda t: (t["name"] not in roots, t["kind"] != "OBJECT", t["name"]))
    for t in order:
        n = t["name"]
        if n.startswith("__") and not a.all_types:
            continue
        if t["kind"] == "SCALAR":
            continue
        label = f"  <== {roots[n]} (entry points)" if n in roots else ""
        if t.get("fields"):
            print(f"\ntype {n}{label}")
            for f in t["fields"]:
                args = ", ".join(f"{x['name']}: {tname(x['type'])}" for x in f["args"])
                print(f"    {f['name']}{'(' + args + ')' if args else ''}: {tname(f['type'])}")
        elif t.get("inputFields"):
            print(f"\ninput {n}")
            for f in t["inputFields"]:
                print(f"    {f['name']}: {tname(f['type'])}")
        elif t.get("enumValues") and not n.startswith("__"):
            print(f"\nenum {n}: {', '.join(v['name'] for v in t['enumValues'])}")
    interesting = re.findall(r'"name": "([^"]*(?:flag|secret|admin|debug|internal|password|token|key)[^"]*)"',
                             json.dumps(schema), re.I)
    if interesting:
        print("\n[!] interesting names:", ", ".join(sorted(set(interesting))))


if __name__ == "__main__":
    main()
