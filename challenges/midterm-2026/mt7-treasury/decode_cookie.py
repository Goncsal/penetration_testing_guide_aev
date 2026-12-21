#!/usr/bin/env python3
"""
Decode a Flask (itsdangerous) session cookie payload.

Flask session cookies are SIGNED but NOT ENCRYPTED, so the payload is readable
by whoever holds the cookie. Format:  <payload>.<timestamp>.<signature>
A leading '.' on the whole cookie means the payload is zlib-compressed.

Used in the Treasury challenge (mt7) to show the 4-digit one-time code was
stored in cleartext in the client-side session cookie (CWE-312).

Usage (this machine's Python is launched as `python` or `py`, not `python3`):
    python -I decode_cookie.py '<full-cookie-value>'
If no argument is given, it decodes the two cookies captured during the session.
"""
import base64, zlib, json, sys


def b64url(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def decode(cookie: str):
    parts = cookie.split(".")
    # leading '.' -> first element is '' and payload is compressed
    compressed = cookie.startswith(".")
    payload_b64 = parts[1] if compressed else parts[0]
    raw = b64url(payload_b64)
    if compressed:
        raw = zlib.decompress(raw)
    return raw.decode("utf-8", "replace")


CAPTURED = {
    "cookie 1 (initial)":
        ".eJyrVipIzUvJzEuPT85PSVWyUrIwNjJT0oGLplYUAAWNDIzMdA0NdQ2NQwzNrIyMrIzN9EwtTY0NDLQNDKwMDJA0lGamKFkZ1QIAdUEYvQ.avc29A.X4JqL0a8guzCqVmhuqj6BxKyiDM",
    "cookie 2 (after resend)":
        ".eJyrVipIzUvJzEuPT85PSVWyUjIwMDNX0oGLplYUAAWNDIzMdA0NdQ2NQwzNrIwsrYws9EzMTUwNLLQNDKwMDJA0lGamKFkZ1QIAdS0YxQ.avc4kA.BqHwsfkgh4mTQv9YUay-5hxCoAY",
}

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(decode(sys.argv[1]))
    else:
        for name, c in CAPTURED.items():
            print(f"{name}:\n  {decode(c)}\n")
