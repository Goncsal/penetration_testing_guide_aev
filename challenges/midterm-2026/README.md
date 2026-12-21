# Midterm 2026 — Dinastia Logistics (calibração do exame)

Fontes: **dois write-ups de colegas**. O primeiro cobre 4 challs (mt1, mt3, mt4, mt9; uma flag, a
do mt9). O segundo abriu 9 dos 10 (0 flags) e trouxe as notas e capturas cruas que estão em
[evidence/](evidence/README.md). Cada playbook tem **Como confirmar** (o teste que prova que é
vulnerável), recon, exploração passo a passo e o que faltou para a flag.

## Formato

- 10 challs no CTFd, **100 pontos cada**, todos no mesmo cenário (Dinastia Logistics: transportes,
  empréstimos, intranet, RH, tesouraria, documentos). Hosts `mtN.chal.deti:<porta>`, flags por
  aluno, em `/flag/flag` (confirmado no mt9). Todos os challs web correm em gunicorn/Flask, exceto
  o mt1 (nginx).
- Cada chall mostra **tags** (categoria), **dificuldade**, **CWEs** e nº de solves. Os CWEs são a
  maior pista: leem-se como a lista de passos ([03-reading-hints](../../00-start/03-reading-hints.md)).
- O que se entrega depois: write-up por chall (URL, tags, CWEs, enumeração, exploração com
  screenshots, impacto + CVSS 3.1, correção) → [07-writeup](../../00-start/07-writeup.md).

## Os challs

| Chall | Porta | Tags | CWEs | Dificuldade (solves) | Cadeia | Playbook |
|---|---|---|---|---|---|---|
| mt1 Perimeter | 8074 | recon, vulnerability-assessment | 200, 209, 284, 497, 538, 548 | easy (6) | robots → listing → backup `.env`+history → Redis (`GET provisioning:flag`, porta do scan) / SNMP / vhost | [mt1](mt1-perimeter/README.md) |
| mt2 Intranet | 8077 | ? (auth / infoleak) | 200, 209, 538, 540, 639 | ? | conta `demo` no HTML → traceback diz `X-DL-Debug` → `debug/env` → IDOR nos documentos | [mt2](mt2-intranet/README.md) |
| mt3 Loans | 8078 | sqli, web | 89, 204 | medium (0) | user enum → SQLi login (`manager' -- #` ou forjar linha) → UNION (4 col.) na pesquisa → dump | [mt3](mt3-loans/README.md) |
| mt4 OpsMonitor | 8079 | inj, web | 78, 179, 184, 1336 | medium-hard (0) | SSTI Jinja2 guardado + blocklist (validar antes de descodificar); "state check" por linha | [mt4](mt4-opsmonitor/README.md) |
| mt5 HR | 8080 | ? (auth) | 203, 307, 347, 613, 798 | ? | usernames públicos + wordlist dada → spray (POST) → cookie "remember me" 30 dias forjado | [mt5](mt5-hr/README.md) |
| mt6 Legacy Diagnostics | 8085 | ? (inj) | 78 | ? | `/cgi-bin/diag.cgi` sem parâmetros → Shellshock pelos headers | [mt6](mt6-legacy-diagnostics/README.md) |
| mt7 Treasury | 8086 | ? (auth) | 307, 347 | ? | par da lista dada → código 2FA **dentro** do cookie Flask `sid` → entrar | [mt7](mt7-treasury/README.md) |
| mt8 Partner Exchange | 8087 | ? (inj, xml) | não registados (611?) | ? | `/import` de feed XML com "templates" → XXE `file:///flag/flag` | [mt8](mt8-partner-exchange/README.md) |
| mt9 Document Viewer | 8088 | lfi, traversal | 22, 73 | easy-medium (2) | `?file=/flag/flag` | [mt9](mt9-document-viewer/README.md) |
| mt10 | ? | xss | ? | ? | ninguém abriu | — |

## Ordem sugerida (o que os dois write-ups mostram)

1. **Uma vulnerabilidade, um passo**: mt9 (traversal), mt7 (ler o cookie), mt8 (XXE), mt6
   (Shellshock). Minutos cada.
2. **Cadeias com o caminho dado**: mt1 (credenciais no backup → `nmap` → Redis), mt5 (wordlist dada),
   mt3 (método SQLi completo), mt2 (seguir o traceback).
3. **O mais difícil**: mt4 (SSTI com blocklist), mt10 (XSS, desconhecido).

## Nível de dificuldade vs. treino

| | Challs de treino (`aev-ctf`) | Midterm |
|---|---|---|
| Passos por chall | 1 (uma vuln → flag) | **2–4 encadeados** (uma fuga dá credenciais/hostnames para o passo seguinte) |
| "easy" | um `robots.txt`, uma listagem | recon completo + usar segredos noutro **serviço** (Redis numa porta que só o scan mostra, SNMP em UDP estranha, vhost) |
| "medium" | UNION numa rota | enumeração + SQLi no login + UNION + dump completo |
| "medium-hard" | SSTI direto | SSTI com **filtro** a contornar (CWE-184/179) |
| auth | uma password por defeito | wordlist **dada** + spray, 2FA, cookies assinados (Flask) |
| Ferramentas | browser + curl | também `nmap`, `nc`/Redis, SNMP, `ffuf` com POST, `flask-unsign`, Host header |
| Solves | — | 0–6 por chall: quem tem o método preparado ganha |

## Lições (porque é que dois alunos fizeram 1/10 e 0/10)

| Erro | Chall | O que fazer |
|---|---|---|
| Tinha as credenciais do Redis mas não sabia **onde** estava o Redis | mt1 (os dois) | `nmap -p-` logo no início em qualquer chall "recon/serviço" |
| Não **leu** um dado que já tinha (cookie com o código 2FA) | mt7 | descodificar tudo o que se captura antes de teorizar; `flask-unsign --decode` |
| A mesma técnica em todo o lado (`; echo`) | mt4, mt6 | cada alvo pede a sua: texto refletido → `{{7*7}}`; CGI sem input → Shellshock |
| O erro dizia o próximo passo (`X-DL-Debug`) e foi ignorado | mt2 | quando um erro nomeia um header/caminho, é o passo seguinte |
| `ffuf` montado no sítio errado (URL em vez do corpo POST) | mt5 | ver o pedido real em F12 → Network; ter o comando testado em casa |
| Adivinhou o catálogo (`sqlite_master`) e a tabela (`vault`) | mt3 | `@@version` / `version()` primeiro, depois `information_schema` |
| Viu o bug fácil e passou à frente | mt9, mt8 | triagem: fazer primeiro os challs de um só passo |

Ver também [00-start/11-exam-strategy.md](../../00-start/11-exam-strategy.md).

## Réplicas para treinar (adivinhadas, não são os challs reais)

[lab/](lab/README.md): `mt3_loans.py` (login com hash verificado no código + UNION em LIKE) e
`mt4_noticeboard.py` (SSTI guardado + blocklist + descodificação depois da validação).
