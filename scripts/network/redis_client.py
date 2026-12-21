#!/usr/bin/env python3
"""Tiny Redis client (pure Python, no redis-cli needed). Speaks RESP properly, so values
with spaces/newlines and binary data work.

    python redis_client.py host                          # PING, interactive prompt
    python redis_client.py host:6379 -a 'p4ss' --info    # who/what/which DBs
    python redis_client.py host -a 'p4ss' --dump         # every key in every DB, by type
    python redis_client.py host -a 'p4ss' --dump 'provisioning:*'
    python redis_client.py host -a 'p4ss' -x 'KEYS *' -x 'GET provisioning:last_sync'
    python redis_client.py host --user default -a 'p4ss' --info      # Redis 6+ ACL user

Exit early on the first auth error and print what the server said: -NOAUTH (needs a
password), -WRONGPASS (wrong one), -ERR unknown command (renamed/disabled: use SCAN for KEYS).
"""
import argparse
import re
import shlex
import socket
import sys

FLAG = re.compile(rb"flag\{[^}]+\}")


class Redis:
    def __init__(self, host, port, timeout=8):
        self.s = socket.create_connection((host, port), timeout=timeout)
        self.f = self.s.makefile("rb")

    def cmd(self, *args):
        out = b"*%d\r\n" % len(args)
        for a in args:
            a = a if isinstance(a, bytes) else str(a).encode()
            out += b"$%d\r\n%s\r\n" % (len(a), a)
        self.s.sendall(out)
        return self.read()

    def read(self):
        line = self.f.readline()
        if not line:
            raise ConnectionError("server closed the connection")
        t, rest = line[:1], line[1:-2]
        if t == b"+":
            return rest.decode(errors="replace")
        if t == b"-":
            return RedisError(rest.decode(errors="replace"))
        if t == b":":
            return int(rest)
        if t == b"$":
            n = int(rest)
            if n < 0:
                return None
            data = self.f.read(n + 2)[:-2]
            return data
        if t == b"*":
            n = int(rest)
            return None if n < 0 else [self.read() for _ in range(n)]
        return line  # unknown (RESP3 etc.): return raw


class RedisError(str):
    pass


def show(v, indent=""):
    if isinstance(v, RedisError):
        return f"{indent}(error) {v}"
    if isinstance(v, bytes):
        try:
            return indent + v.decode()
        except UnicodeDecodeError:
            return indent + repr(v)
    if isinstance(v, list):
        if not v:
            return indent + "(empty list)"
        return "\n".join(f"{indent}{i + 1}) " + show(x).lstrip() for i, x in enumerate(v))
    return f"{indent}{v}"


def flags_in(v):
    if isinstance(v, bytes):
        return FLAG.findall(v)
    if isinstance(v, list):
        return [f for x in v for f in flags_in(x)]
    if isinstance(v, str):
        return FLAG.findall(v.encode())
    return []


def all_keys(r, pattern):
    keys, cur = [], b"0"
    while True:
        res = r.cmd("SCAN", cur, "MATCH", pattern, "COUNT", 1000)
        if isinstance(res, RedisError):          # SCAN disabled? fall back to KEYS
            res2 = r.cmd("KEYS", pattern)
            return res2 if isinstance(res2, list) else []
        cur, batch = res[0], res[1]
        keys += batch
        if cur in (b"0", "0"):
            return sorted(set(keys))


def read_key(r, k):
    t = r.cmd("TYPE", k)
    if t == "string":
        v = r.cmd("GET", k)
    elif t == "hash":
        v = r.cmd("HGETALL", k)
    elif t == "list":
        v = r.cmd("LRANGE", k, 0, -1)
    elif t == "set":
        v = r.cmd("SMEMBERS", k)
    elif t == "zset":
        v = r.cmd("ZRANGE", k, 0, -1, "WITHSCORES")
    elif t == "stream":
        v = r.cmd("XRANGE", k, "-", "+")
    else:
        v = r.cmd("DUMP", k)
    return t, v


def dbs_with_keys(r):
    info = r.cmd("INFO", "keyspace")
    if isinstance(info, bytes):
        found = [int(x) for x in re.findall(rb"^db(\d+):", info, re.M)]
        if found:
            return found
    return [0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="host[:port] (default port 6379)")
    ap.add_argument("-a", "--password")
    ap.add_argument("--user", help="ACL username (Redis 6+), sent as AUTH <user> <pass>")
    ap.add_argument("-n", "--db", type=int, help="SELECT this DB first")
    ap.add_argument("-x", "--exec", action="append", default=[], help="command to run (repeatable)")
    ap.add_argument("--info", action="store_true", help="server/version/config/keyspace overview")
    ap.add_argument("--dump", nargs="?", const="*", metavar="PATTERN", help="read every key (all DBs)")
    a = ap.parse_args()

    host, _, port = a.target.partition(":")
    r = Redis(host, int(port or 6379))

    if a.password:
        res = r.cmd("AUTH", a.user, a.password) if a.user else r.cmd("AUTH", a.password)
        print(f"[auth] {show(res)}")
        if isinstance(res, RedisError):
            sys.exit(1)
    pong = r.cmd("PING")
    print(f"[ping] {show(pong)}")
    if isinstance(pong, RedisError) and "NOAUTH" in pong:
        sys.exit("[!] password required: look for REDIS_PASSWORD / requirepass / redis-cli -a in leaks")
    if a.db is not None:
        print(f"[select {a.db}] {show(r.cmd('SELECT', a.db))}")

    found = []
    if a.info:
        for c in (["INFO", "server"], ["INFO", "keyspace"], ["ACL", "WHOAMI"], ["DBSIZE"],
                  ["CONFIG", "GET", "dir"], ["CONFIG", "GET", "dbfilename"], ["CLIENT", "LIST"]):
            v = r.cmd(*c)
            print(f"\n> {' '.join(c)}\n{show(v)}")
            found += flags_in(v)

    for line in a.exec:
        v = r.cmd(*shlex.split(line))
        print(f"\n> {line}\n{show(v)}")
        found += flags_in(v)

    if a.dump is not None:
        for db in ([a.db] if a.db is not None else dbs_with_keys(r)):
            r.cmd("SELECT", db)
            keys = all_keys(r, a.dump)
            print(f"\n=== db{db}: {len(keys)} keys matching {a.dump!r}")
            for k in keys:
                t, v = read_key(r, k)
                ttl = r.cmd("TTL", k)
                print(f"\n[{t}] {show(k)}  (ttl {ttl})\n{show(v, '    ')}")
                found += flags_in(v) + flags_in(k)

    if not (a.info or a.exec or a.dump is not None):
        print("interactive: type Redis commands (KEYS *, GET k, INFO, quit)")
        while True:
            try:
                line = input("redis> ").strip()
            except EOFError:
                break
            if line.lower() in ("quit", "exit"):
                break
            if line:
                v = r.cmd(*shlex.split(line))
                print(show(v))
                found += flags_in(v)

    for f in sorted(set(found)):
        print(f"[FLAG] {f.decode()}")


if __name__ == "__main__":
    main()
