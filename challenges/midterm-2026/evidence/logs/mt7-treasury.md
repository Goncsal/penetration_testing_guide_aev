# http://mt7.chal.deti:8086
## CWE-307, CWE-347
### The group's wire-transfer desk: account balances, transfer requests and the treasury console. Sign-in is two steps — a password, then a one-time code.

after loggin in with the first user from the wordlist

i get to 4 digit verification code

![sid cookie](../screenshots/mt7-sid-cookie.png)

and this cookie:
.eJyrVipIzUvJzEuPT85PSVWyUrIwNjJT0oGLplYUAAWNDIzMdA0NdQ2NQwzNrIyMrIzN9EwtTY0NDLQNDKwMDJA0lGamKFkZ1QIAdUEYvQ.avc29A.X4JqL0a8guzCqVmhuqj6BxKyiDM
when i click resend code the cookie changes
.eJyrVipIzUvJzEuPT85PSVWyUjIwMDNX0oGLplYUAAWNDIzMdA0NdQ2NQwzNrIwsrYws9EzMTUwNLLQNDKwMDJA0lGamKFkZ1QIAdS0YxQ.avc4kA.BqHwsfkgh4mTQv9YUay-5hxCoAY


i think i would need to do something connected with alg:none and forge the toke (because we can see it so we can alter it)

![creds](../screenshots/mt7-creds-list.png)