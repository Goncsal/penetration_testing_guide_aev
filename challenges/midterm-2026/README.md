# Midterm 2026 — Dinastia Logistics (calibração do exame)

Fonte: o write-up de um colega (4 dos 10 challs). Cada playbook tem **Como confirmar** (o teste
que prova que é vulnerável), recon, exploração passo a passo e o que faltou para a flag.

## Formato

- 10 challs no CTFd, **100 pontos cada**, todos no mesmo cenário (Dinastia Logistics: transportes,
  empréstimos, monitorização, documentos). Hosts `mtN.chal.deti:<porta>`, flags por aluno, em
  `/flag/flag` (confirmado no mt9).
- Cada chall mostra **tags** (categoria), **dificuldade**, **CWEs** e nº de solves. Os CWEs são a
  maior pista: leem-se como a lista de passos ([03-reading-hints](../../00-start/03-reading-hints.md)).
- O que se entrega depois: write-up por chall (URL, tags, CWEs, enumeração, exploração com
  screenshots, impacto + CVSS 3.1, correção) → [07-writeup](../../00-start/07-writeup.md).

## Os challs conhecidos

| Chall | Porta | Tags | CWEs | Dificuldade (solves) | Cadeia | Playbook |
|---|---|---|---|---|---|---|
| mt1 Perimeter | 8074 | recon, vulnerability-assessment | 200, 209, 284, 497, 538, 548 | easy (6) | robots → listing → backup `.env`+history → Redis/SNMP/vhost | [mt1](mt1-perimeter/README.md) |
| mt3 Loans | 8078 | sqli, web | 89, 204 | medium (0) | user enum → SQLi login (forjar linha) → UNION na pesquisa → dump | [mt3](mt3-loans/README.md) |
| mt4 OpsMonitor | 8079 | inj, web | 179, 184, 1336 | medium-hard (0) | SSTI Jinja2 guardado + blocklist (validar antes de descodificar) | [mt4](mt4-opsmonitor/README.md) |
| mt9 Document Viewer | 8088 | lfi, traversal | 22, 73 | easy-medium (2) | `?file=/flag/flag` | [mt9](mt9-document-viewer/README.md) |
| mt2, mt5–mt8, mt10 | ? | ? | ? | ? | desconhecidos (nas tabs do colega: "Directory", "403", "404", mt6) | — |

## Nível de dificuldade vs. treino

| | Challs de treino (`aev-ctf`) | Midterm |
|---|---|---|
| Passos por chall | 1 (uma vuln → flag) | **2–4 encadeados** (uma fuga dá credenciais/hostnames para o passo seguinte) |
| "easy" | um `robots.txt`, uma listagem | recon completo + usar segredos noutro **serviço** (Redis, SNMP em porta UDP estranha, vhost) |
| "medium" | UNION numa rota | enumeração + SQLi no login que **não** se resolve com `'-- -` + UNION + dump completo |
| "medium-hard" | SSTI direto | SSTI com **filtro** a contornar (CWE-184/179) |
| Ferramentas | browser + curl | também `nc`/Redis, SNMP, Host header, scripts próprios |
| Solves | — | 0–6 por chall: quem tem o método preparado ganha |

O repo cobre cada técnica isolada; para o exame o que conta é **encadear** e **não parar** a meio:
[00-start/11-exam-strategy.md](../../00-start/11-exam-strategy.md).

## Réplicas para treinar (adivinhadas, não são os challs reais)

[lab/](lab/README.md): `mt3_loans.py` (login com hash verificado no código + UNION em LIKE) e
`mt4_noticeboard.py` (SSTI guardado + blocklist + descodificação depois da validação).
