# Business logic flaws (CWE-840, CWE-841, CWE-20, CWE-362)

**Signs**: money, balances, loans, transfers, carts, coupons, points, quotas, approvals,
multi-step wizards. The code is "correct" but trusts the **range**, **order** or **count** of
actions. Usually the flag is "buy the flag item", "approve a loan over the limit", "reach balance X".

## Confirm (one probe each)
| Try | You see | Flaw |
|---|---|---|
| amount `-100`, qty `-1`, `0`, `0.001`, `1e9`, `99999999999` | accepted; balance goes **up** / total negative | no range check |
| transfer to yourself / from another account id | balance changes | missing ownership check ([idor](idor.md)) |
| price / total / discount field in the request | your value is used | client-side trust ([client-side-trust](../03-auth/client-side-trust.md)) |
| call step 3 of a wizard (confirm/approve) without steps 1–2 | done | workflow not enforced (CWE-841) |
| same coupon / voucher / "claim bonus" twice | applied twice | single-use not enforced |
| 20 identical requests **in parallel** (withdraw, redeem) | more succeed than the balance allows | race condition (CWE-362) |
| `role`/`status`/`approved` field added to the request | stored | [mass-assignment](mass-assignment.md) |

## Exploit
```bash
curl -s -b cj $T/transfer -d 'to=me&amount=-1000'
# race: 20 parallel requests
seq 20 | xargs -P20 -I{} curl -s -b cj -o /dev/null -w '%{http_code}\n' $T/redeem -d 'code=WELCOME'
```
Burp: Repeater → "Send group in parallel" for races; Intruder for value sweeps.

## Why it happens
Server-side code validates format but not meaning: sign/range of numbers, state of the workflow,
whether an action was already done, and doesn't lock shared state between concurrent requests.

## Fix
Validate ranges and ownership on the server, recompute prices server-side, keep workflow state
server-side, idempotency keys / DB transactions with row locks for balance changes.

**Explain it (exam)**: "Business logic flaw (CWE-840): the transfer endpoint accepts a negative
amount, so sending `-1000` credits our account. Fix: server-side range validation and
transactional balance checks."
