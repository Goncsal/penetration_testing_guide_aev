# Os meus write-ups

Challs de treino resolvidos por mim, um por pasta: `writeups/<tipo>/<chall>/README.md`.
Formato: [_TEMPLATE.md](_TEMPLATE.md). Para o mapa dos challs conhecidos ver [../README.md](../README.md);
CWE → nota em [../cwe-map.md](../cwe-map.md).

| Tipo | Chall | Vuln | CWE | Write-up |
|---|---|---|---|---|
| infoleak | leak2 | rota de debug escondida `/debug/env` (env vars) | CWE-489 | [leak2](infoleak/leak2/README.md) |
| infoleak | leak3 | listagem de diretório `/public/` (fuzz com `/` no fim) | CWE-548 | [leak3](infoleak/leak3/README.md) |
| infoleak | leak4 | `.git` exposto → flag em `/.git/logs/HEAD` | CWE-538 | [leak4](infoleak/leak4/README.md) |
| infoleak | leak5 | IDOR (admin = id 7) + `?verbose=true` | CWE-639 | [leak5](infoleak/leak5/README.md) |
| infoleak | leak6 | flag no payload do JWT (guest) → jwt.io | CWE-200 | [leak6](infoleak/leak6/README.md) |
| infoleak | leak7 | oráculo de prefixo (`flag{` → yes) | CWE-200 | [leak7](infoleak/leak7/README.md) |
| infoleak | leak8 | `robots.txt` `Disallow:` → rota escondida com a flag | CWE-200 | [leak8](infoleak/leak8/README.md) |
| infoleak | leak9 | flag num comentário HTML em `/` (view-source) | CWE-200 | [leak9](infoleak/leak9/README.md) |
| infoleak | leak10 | erro verboso: `/crash` → traceback com a flag | CWE-209 | [leak10](infoleak/leak10/README.md) |
| sqli | sqli1 | login bypass (SQLite): `' OR 1=1; -- ` no username | CWE-89 | [sqli1](sqli/sqli1/README.md) |
| sqli | sqli3 | UNION 4 colunas em `/photo/<id>` (SQLite) → `vault.secret` | CWE-89 | [sqli3](sqli/sqli3/README.md) |
| sqli | sqli4 | pesquisa `q` → sqlmap UNION 3 colunas (SQLite) → dump do `content` | CWE-89 | [sqli4](sqli/sqli4/README.md) |
| sqli | sqli7 | `/l/<id>*` → sqlmap boolean/time/UNION (SQLite); via pensada: OOB (a app busca o URL) | CWE-89 | [sqli7](sqli/sqli7/README.md) |
