# leak5 — IDOR no perfil do admin (id 7) + `?verbose=true`

| | |
|---|---|
| Tipo | infoleak |
| Alvo | `http://leak5.chal.deti:8014` |
| CWEs dados | CWE-639 (Authorization Bypass Through User-Controlled Key, ou seja IDOR) |
| Dicas dadas | "Profiles in a row one keeps far more than it should count them, then ask more" (dificuldade: hard) |
| Flag | submetida na plataforma |

## TL;DR (para o exame)

Enumerar os ids dos perfis (1…7): o 7 é o `admin`. Pedir o perfil do admin com `?verbose=true`
faz a API devolver o objeto inteiro, com campos escondidos, e a flag está num deles.

## Como reconhecer

- CWE-639 = o id do objeto vem do cliente e o servidor não verifica se ele o pode ver (IDOR).
- "Profiles in a row" = ids sequenciais. "count them" = enumerar os ids.
- "one keeps far more than it should" = um perfil tem dados a mais (segredo).
- "then ask more" = pedir à API mais campos do que os que mostra por omissão.

## Passo a passo

1. `/` → "API / Directory service / profile".
2. O link do perfil devolve o utilizador 1: `{"email":"alice@example.com","id":1,"username":"alice"}`.
3. Incrementei o id: o 7 é `admin`. Acima do 7 não existe nenhum.
4. Vi o pedido exato no browser: F12 → Network → clicar no pedido (URL, parâmetros, resposta).
   "Copy as cURL" passa-o para o terminal.
5. "ask more": acrescentei `?verbose=true` ao pedido do perfil 7 → a resposta traz campos a
   mais, incluindo a flag.

## Payload / exploit final

```bash
curl -s "http://leak5.chal.deti:8014/<rota do perfil>/7?verbose=true"
```
Outros interruptores a tentar se `verbose` falhar: `?debug=1`, `?full=1`, `?fields=*`,
`?include=all`, `?expand=*`, ou fazer fuzz ao nome do parâmetro com
`burp-parameter-names.txt` e `-fs <tamanho normal>`.

## Porque funciona

Duas falhas juntas:
1. **IDOR (CWE-639):** o servidor devolve qualquer perfil pelo id que o cliente manda, sem
   verificar se quem pede pode ver esse perfil. Os ids são sequenciais, por isso enumeram-se.
2. **Exposição excessiva de dados:** com `verbose=true` a API serializa o objeto inteiro da base
   de dados (campos internos e segredos) em vez de só os campos públicos.

## Correção

Verificar no servidor se quem pede é dono do objeto (ou tem permissão) antes de o devolver.
Serializar só uma allowlist de campos públicos, nunca o objeto inteiro, e não ter interruptores
de "verbose"/debug acessíveis ao cliente.

## Becos sem saída / notas

- Ids acima do 7 não existem; enumerar mais não ajuda. A segunda metade da dica ("ask more")
  aponta para um **parâmetro**, não para mais ids.

## Notas relacionadas

- [idor](../../../../04-access-control/idor.md)
- [parameter-discovery](../../../../01-recon/parameter-discovery.md)
