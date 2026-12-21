# Why it happens & how to fix it — every vuln on one page

For the write-up / exam: **name it precisely → say why the code is vulnerable → give the fix**.
Each row links to the note whose `## Why it happens` / `## Fix` / **Explain it (exam)** sections
have vulnerable vs fixed code and a ready-made sentence.

The one idea behind most of them: **the program trusts something the user controls** — as code
(injection), as identity (auth), as permission (access control), or as "nobody will find it" (leaks).

## Information leakage
| Vuln | Why it happens | Fix | CWE | Note |
|---|---|---|---|---|
| HTML comments | dev notes in templates are sent to the browser | server-side comments, strip in build | 615 | [source-comments](../02-info-leak/source-comments.md) |
| robots.txt paths | robots lists hidden paths, which aren't protected | real access control | 200 | [robots-sitemap](../02-info-leak/robots-sitemap.md) |
| Directory listing | autoindex on a folder without index | disable listing, move private files | 548 | [directory-listing](../02-info-leak/directory-listing.md) |
| Backup files | `.bak`/`~`/`.sql` left in the web root, served raw | keep outside web root, deny patterns | 530 | [backup-files](../02-info-leak/backup-files.md) |
| Exposed `.git` | deployed with `git clone` into the web root | deploy artefacts, block `/.git`, rotate secrets | 527/538 | [exposed-git](../02-info-leak/exposed-git.md) |
| Debug routes | dev helpers shipped to prod without auth | remove in prod builds | 489 | [debug-endpoints](../02-info-leak/debug-endpoints.md) |
| Verbose errors | debug mode / exception text returned | generic errors, log server-side | 209 | [verbose-errors](../02-info-leak/verbose-errors.md) |
| JS secrets | keys/ids/routes in client bundles | secrets server-side, authorize the API | 200/615 | [js-secrets](../02-info-leak/js-secrets.md) |
| Yes/no oracle | app reveals result of comparing input with a secret | no partial compares, constant-time, rate limit | 203 | [oracles](../02-info-leak/oracles.md) |

## Authentication & sessions
| Vuln | Why it happens | Fix | CWE | Note |
|---|---|---|---|---|
| Default creds | vendor/onboarding password never changed | random initial creds, forced change | 1392/521 | [default-creds](../03-auth/default-creds.md) |
| Brute force | unlimited attempts + weak passwords | rate limit, lockout, MFA, banned list | 307/521 | [brute-force](../03-auth/brute-force.md) |
| User enumeration | different message/timing for unknown user | identical responses | 204 | [user-enumeration](../03-auth/user-enumeration.md) |
| Role in cookie / hidden field | authorization data stored client-side, unsigned | server-side session state / signed tokens | 602/565 | [client-side-trust](../03-auth/client-side-trust.md) |
| Referer / XFF gate | access decided by client-sent headers | real authn/authz, trusted proxy config | 290/293 | [trusted-headers](../03-auth/trusted-headers.md) |
| Weak password storage | base64 / unsalted MD5 | Argon2id / bcrypt | 522/916 | [credential-storage](../03-auth/credential-storage.md) |
| Predictable tokens | token = hash(user, time) or `random` | CSPRNG ≥128 bit | 330/331 | [predictable-tokens](../03-auth/predictable-tokens.md) |
| Password reset | deterministic / reusable / non-expiring reset token | random single-use expiring token | 640 | [password-reset](../03-auth/password-reset.md) |
| Session fixation | same sid before and after login | regenerate sid at login | 384 | [session-fixation](../03-auth/session-fixation.md) |
| Session hijack | sid leaked (logs, URL, XSS) / not invalidated | HttpOnly/Secure, invalidate on logout, timeouts | 200/613 | [session-hijack](../03-auth/session-hijack.md) |
| Token in URL | bearer token in links → history/logs/Referer | tokens in cookies/headers, one-time links | 598 | [token-in-url](../03-auth/token-in-url.md) |
| JWT | `alg:none` accepted / weak secret / secrets in payload | pin alg, strong key, no secrets in claims | 347/200 | [jwt](../03-auth/jwt.md) |

## Access control
| Vuln | Why it happens | Fix | CWE | Note |
|---|---|---|---|---|
| IDOR | checks login, not ownership of the object | per-object authorization | 639 | [idor](../04-access-control/idor.md) |
| Forced browsing / 403 bypass | link hidden but route unprotected; proxy vs app path mismatch | authorization in the app, deny by default | 425/862 | [forced-browsing](../04-access-control/forced-browsing.md) |
| Mass assignment | whole request body bound to the model | allowlist writable fields | 915 | [mass-assignment](../04-access-control/mass-assignment.md) |
| Business logic | format validated, not meaning (negative amounts, skipped steps, races) | server-side range/state checks, transactions | 840/841/362 | [business-logic](../04-access-control/business-logic.md) |

## Injection (data becomes code)
| Vuln | Why it happens | Fix | CWE | Note |
|---|---|---|---|---|
| OS command injection | input inside a string run by a shell | argument array, no shell, allowlist | 78 | [cmdi](../05-injection/cmdi.md) |
| …filter bypass | denylist misses a separator (newline, `$()`) | same + allowlist instead of denylist | 78/184 | [cmdi-filter-bypass](../05-injection/cmdi-filter-bypass.md) |
| …WAF bypass | WAF and app parse params/encoding differently | fix the app; one decode, no duplicate params | 78/174 | [cmdi-waf-evasion](../05-injection/cmdi-waf-evasion.md) |
| …blind / OOB | output hidden but command still runs | same as cmdi | 78 | [cmdi-blind-oob](../05-injection/cmdi-blind-oob.md) |
| …second order | validated for storage, used later in a shell | validate/escape at point of use | 78 | [cmdi-second-order](../05-injection/cmdi-second-order.md) |
| PATH hijack | tool called by name, writable dir first in PATH | absolute paths, fixed PATH | 426/427 | [cmdi-path-hijack](../05-injection/cmdi-path-hijack.md) |
| Argument injection | value starting with `-` parsed as an option | `--` end of options, validation | 88 | [argument-injection](../05-injection/argument-injection.md) |
| SQL injection | input concatenated into SQL text | parameterised queries | 89 | [06-sqli](../06-sqli/README.md), [sqlmap step 6](../tools/sqlmap.md#step-6--explain-what-sqlmap-did-write-up--exam) |
| SQLi in identifiers | table/column names can't be parameters | map through an allowlist | 89 | [file-read-write](../06-sqli/file-read-write.md) |
| SSTI | user input becomes template source | pass input as template variables | 1336/94 | [ssti](../05-injection/ssti.md) |
| Code injection | `eval`/`include` on input | real parsers, allowlists | 94/95/98 | [code-injection](../05-injection/code-injection.md) |
| XXE | XML parser with external entities on | disable DTD/entities | 611 | [xxe](../05-injection/xxe.md) |
| SSRF | server fetches any user URL/scheme | scheme+host allowlist, block internal IPs | 918 | [ssrf](../05-injection/ssrf.md) |
| Deserialization | `pickle`/`unserialize` on client data | JSON / signed data | 502 | [deserialization](../05-injection/deserialization.md) |
| LFI / traversal | path built from input, not confined | allowlist / canonicalise + prefix check | 22/98 | [lfi-path-traversal](../05-injection/lfi-path-traversal.md) |
| File upload | executable extension stored in web root | random names outside web root, allowlist | 434 | [file-upload](../05-injection/file-upload.md) |
| Shellshock | old bash runs code after function defs in env vars (CGI headers) | patch bash | 78 | [shellshock](../05-injection/shellshock.md) |
| GraphQL | resolvers without authz / with SQL concat; introspection on | per-resolver authz, params, no introspection | 862/89 | [graphql](../05-injection/graphql.md) |
| NoSQL injection | request object passed into a Mongo query, `{"$ne":…}` becomes an operator | cast to string, schema validation | 943 | [nosqli](../05-injection/nosqli.md) |
| Prompt injection | instructions and data in one channel for the LLM | secrets/authz outside the model | 1427 | [prompt-injection](../05-injection/prompt-injection.md) |

## Client side
| Vuln | Why it happens | Fix | CWE | Note |
|---|---|---|---|---|
| Reflected XSS | parameter echoed into HTML without encoding | context-aware encoding, CSP | 79 | [reflected](../07-xss-client-side/reflected.md) |
| Stored XSS | saved input rendered raw for everyone | encoding / sanitizer, CSP | 79 | [stored](../07-xss-client-side/stored.md) |
| DOM XSS | JS writes URL data into `innerHTML`/`eval` | `textContent`, DOMPurify, Trusted Types | 79 | [dom](../07-xss-client-side/dom.md) |
| Cookie theft | XSS + session cookie without HttpOnly | HttpOnly, CSP | 79/1004 | [cookie-theft](../07-xss-client-side/cookie-theft.md) |
| CSRF | browser auto-sends cookies on cross-site requests | CSRF tokens, SameSite, Origin check | 352 | [csrf](../07-xss-client-side/csrf.md) |
| CORS | any Origin reflected with credentials | exact origin allowlist | 942 | [cors](../07-xss-client-side/cors.md) |

## Network, binaries, system
| Vuln | Why it happens | Fix | CWE | Note |
|---|---|---|---|---|
| SNMP `public` | v1/v2c default community in clear text | SNMPv3 authPriv / ACLs | 1392 | [snmp](../09-network/snmp.md) |
| Stack overflow / ret2win | unbounded copy into a stack buffer | bounded reads, canaries, PIE | 121/242 | [ret2win](../10-pwn/ret2win.md) |
| ROP | overflow + NX → reuse existing code | same + ASLR/RELRO | 121 | [rop-basics](../10-pwn/rop-basics.md) |
| Format string | `printf(user)` | `printf("%s", user)` | 134 | [format-string](../10-pwn/format-string.md) |
| Privilege escalation | privileged program the user can influence (sudo/SUID/cron) | least privilege, safe sudo rules | 250/269 | [privesc-basics](../11-post-exploitation/privesc-basics.md) |
| WordPress | outdated plugins, weak admin, admin = code exec | patch, MFA, `DISALLOW_FILE_MODS` | 1395 | [wordpress](../08-vuln-apps/wordpress.md) |

Practice apps show the fix themselves: DVWA's **impossible** security level → *View Source* is the
secure version of each module ([dvwa](../08-vuln-apps/dvwa.md)).
