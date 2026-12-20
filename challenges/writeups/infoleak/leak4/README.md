# leak4 — `.git` exposto, flag numa mensagem de commit em `/.git/logs/HEAD`

| | |
|---|---|
| Tipo | infoleak |
| Alvo | `http://leak4.chal.deti:8013` |
| CWEs dados | CWE-538 (Insertion of Sensitive Information into Externally-Accessible File or Directory) |
| Dicas dadas | "All the changes kept even the ones thrown away read the old pages" (dificuldade: medium) |
| Flag | submetida na plataforma |

## TL;DR (para o exame)

`/.git/` está exposto. O `config` tem credenciais que não servem para nada (isco). A flag está
numa mensagem de commit antiga, visível em texto simples em `/.git/logs/HEAD` (o reflog).

## Como reconhecer

- CWE-538 = ficheiro ou pasta com informação sensível acessível pela web.
- "All the changes kept" = histórico de versões (git). "even the ones thrown away" = commits
  antigos ou apagados. "read the old pages" = ler o histórico, não só a versão atual.
- Página: "Build host / Release v1.4.2 / changelog" → cheira a repositório de código.

## Passo a passo

1. `/` mostra "Build host, Release v1.4.2, changelog". `changelog.md` não está acessível.
2. ffuf encontrou `/.git/` com `HEAD`, `index` e `config`.
3. `/.git/config` tem credenciais, mas não há onde as usar (isco).
4. Li o histórico: `curl -s $T/.git/logs/HEAD` → a flag está na mensagem de um commit.

## Payload / exploit final

```bash
curl -s http://leak4.chal.deti:8013/.git/logs/HEAD | grep -o 'flag{[^}]*}'
```
Alternativa completa: `git-dumper $T/.git/ out_repo && cd out_repo && git log --all`.

## Porque funciona

A pasta `.git` foi copiada para a raiz web junto com o site. O git guarda em `logs/HEAD` um
registo (reflog) de todas as mudanças de HEAD, com a mensagem de cada commit, mesmo dos que
foram desfeitos com `reset` ou `amend`. É texto simples, por isso basta um GET para ler o
histórico todo.

## Correção

Não fazer deploy da pasta `.git` (copiar só os ficheiros do build ou usar `git archive`) e
bloquear `/.git` no servidor web. Nunca pôr segredos em commits: um segredo commitado fica no
histórico mesmo depois de ser "apagado", por isso tem de ser rodado.

## Becos sem saída / notas

- As credenciais em `.git/config` não levam a lado nenhum: não há página de login.
- Achei que só existia `/.git/HEAD`. O ffuf com `common.txt` só encontra alguns ficheiros do
  `.git`, por isso é preciso **saber de cor** o que está lá dentro. Quando se encontra `/.git/`,
  pedir logo: `logs/HEAD`, `COMMIT_EDITMSG`, `ORIG_HEAD`, `packed-refs`, `config`. Se não chegar,
  usar git-dumper. Tabela completa em [exposed-git](../../../../02-info-leak/exposed-git.md).

## Notas relacionadas

- [exposed-git](../../../../02-info-leak/exposed-git.md)
- [git-dumper](../../../../tools/git-dumper.md)
