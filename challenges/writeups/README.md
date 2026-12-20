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
