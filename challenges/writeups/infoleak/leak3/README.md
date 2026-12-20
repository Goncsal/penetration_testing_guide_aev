# leak3 — Listagem de diretório em `/public/`

| | |
|---|---|
| Tipo | infoleak |
| Alvo | `http://leak3.chal.deti:8012` |
| CWEs dados | CWE-548 (Exposure of Information Through Directory Listing) |
| Dicas dadas | "Open shelving today every drawer left ajar come, take a long look" (dificuldade: easy) |
| Flag | `flag{cc2b2ec7149e7196e143e829c8483a6f}` |

## TL;DR (para o exame)

A pasta `/public/` tem a listagem de diretório ligada. Só responde **com a barra no fim**, por
isso o fuzz em `$T/FUZZ` não a encontra e é preciso `$T/FUZZ/`. Sacar todos os ficheiros listados
e fazer grep por `flag{`.

## Como reconhecer

- CWE-548 = o servidor lista o conteúdo de uma pasta (página "Index of /…" ou lista de links).
- "open shelving" / "every drawer left ajar" = pastas abertas, com o conteúdo à vista.
  "take a long look" = ver todos os ficheiros listados, não só o primeiro.

## Passo a passo

1. Fuzz com SecLists `common.txt` em `/FUZZ`: nenhum resultado.
2. Fuzz outra vez com `/` no fim do URL → aparece a pasta com a listagem.
   ```bash
   export T=http://leak3.chal.deti:8012
   ffuf -u $T/FUZZ/ -w /usr/share/seclists/Discovery/Web-Content/common.txt -mc all -fc 404
   ```
3. Abri a listagem, vi os ficheiros e encontrei a flag num deles.

## Payload / exploit final

```bash
wget -r -np -nH -q http://leak3.chal.deti:8012/public/ && grep -rI 'flag{' .
```

## Porque funciona

O servidor está configurado para gerar um índice automático quando se pede uma pasta sem
`index.html` (autoindex / `Options +Indexes`). Assim, qualquer pessoa vê e descarrega todos os
ficheiros da pasta, incluindo os que nunca foram ligados a partir do site.

## Correção

Desligar a listagem de diretórios (Apache `Options -Indexes`, nginx `autoindex off`, não servir
pastas com `http.server`/static sem index). Não deixar ficheiros sensíveis em pastas públicas.

## Becos sem saída / notas

- `common.txt` tem `public`, mas o fuzz em `/FUZZ` não encontrou nada. Causas prováveis:
  - `/public` sem barra devolve um redirect `308` (Flask) para `/public/`. O ffuf, por omissão,
    só mostra 200-299, 301, 302, 307, 401, 403, 405 e 500, por isso o 308 fica escondido.
    Usar sempre `-mc all -fc 404`.
  - Ou `/public` sem barra dá 404 e só `/public/` responde. Fazer fuzz com `$T/FUZZ/`.
  - **Foi este o caso:** só funcionou com a barra no fim.
- Regra para o exame: com CWE-548 ou outra dica de "pastas", fazer fuzz **com e sem** `/` no fim.

## Notas relacionadas

- [directory-listing](../../../../02-info-leak/directory-listing.md)
- [ffuf](../../../../tools/ffuf.md)
