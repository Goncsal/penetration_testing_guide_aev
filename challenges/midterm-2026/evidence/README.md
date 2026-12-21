# Evidência crua do segundo write-up (midterm 2026)

Notas e capturas feitas **durante** o exame por um segundo colega (0/10 resolvidos, 9 abertos;
o mt10, XSS, não foi aberto). Ficam aqui tal como foram tiradas (com os erros de digitação e os
caracteres partidos do terminal) para se poder ver exatamente o que cada chall devolve. A análise
está nos playbooks de cada chall. As horas vão de ~13:49 a ~16:28 UTC de 2026-11-13.

## logs/

| Ficheiro | Chall | Alvo | Conteúdo |
|---|---|---|---|
| [mt1-perimeter.md](logs/mt1-perimeter.md) | [mt1](../mt1-perimeter/README.md) | `10.110.3.72:8074` | página inicial, `robots.txt`, `tar` do backup, `.env`, `.bash_history`, `redis instructions.txt` |
| [mt2-intranet.md](logs/mt2-intranet.md) | [mt2](../mt2-intranet/README.md) | `mt2:8077` | tentativas de SQLi no login, HTML com `demo`/`demo123`, traceback do `/reports?year=` com `X-DL-Debug` |
| [mt3-loans.md](logs/mt3-loans.md) | [mt3](../mt3-loans/README.md) | `mt3:8078` | página de login, "invalid user"/"bad password", `manager' -- #`, payloads UNION |
| [mt4-opsmonitor.md](logs/mt4-opsmonitor.md) | [mt4](../mt4-opsmonitor/README.md) | `mt4:8079` | descrição do chall, CWEs (inclui 78) |
| [mt5-hr.md](logs/mt5-hr.md) | [mt5](../mt5-hr/README.md) | `mt5:8080` | `/reset`, página de login com "Meet the team" (`data-username`) — cortado no fim |
| [mt6-legacy-diagnostics.md](logs/mt6-legacy-diagnostics.md) | [mt6](../mt6-legacy-diagnostics/README.md) | `mt6:8085` | duas respostas do `/cgi-bin/diag.cgi` (valores diferentes), página inicial |
| [mt7-treasury.md](logs/mt7-treasury.md) | [mt7](../mt7-treasury/README.md) | `mt7:8086` | os dois cookies `sid` (antes/depois de "resend code") |
| [mt8-partner-exchange.md](logs/mt8-partner-exchange.md), [mt8-partner-exchange-home.html](logs/mt8-partner-exchange-home.html) | [mt8](../mt8-partner-exchange/README.md) | `mt8:8087` | headers + página inicial (feed XML, `/catalogue`, `/import`) |
| [mt9-document-viewer.md](logs/mt9-document-viewer.md) | [mt9](../mt9-document-viewer/README.md) | `mt9:8088` | lista de documentos `?file=…` |

## screenshots/

| Ficheiro | Chall | Mostra |
|---|---|---|
| [mt2-directory.png](screenshots/mt2-directory.png) | mt2 | "Who is who" com a conta `demo`: UIDs 1–6, departamentos, nº de documentos, menu "Admin · NOC" |
| [mt3-union-4-columns.png](screenshots/mt3-union-4-columns.png) | mt3 | `UNION SELECT 1,'AAA','BBB','CCC'` → colunas 2–4 visíveis |
| [mt5-team-cards.png](screenshots/mt5-team-cards.png) | mt5 | "Meet the team": 9 nomes, cargos e `@username` antes do login |
| [mt7-sid-cookie.png](screenshots/mt7-sid-cookie.png) | mt7 | DevTools → Storage: cookie `sid` (HttpOnly, Lax) |
| [mt7-creds-list.png](screenshots/mt7-creds-list.png) | mt7 | a lista de credenciais dada com o chall |

## Ficheiros dados com os challs

- [mt5-hr/wordlist.txt](../mt5-hr/wordlist.txt) — 60 passwords (HR).
- [mt7-treasury/creds.txt](../mt7-treasury/creds.txt) — 20 pares `user:password` (Treasury).

## Script

- [mt7-treasury/decode_cookie.py](../mt7-treasury/decode_cookie.py) — descodifica um cookie de
  sessão Flask (base64url + zlib) e mostra o `pending_code` do 2FA. Equivale a
  `flask-unsign --decode --cookie '<sid>'`.
