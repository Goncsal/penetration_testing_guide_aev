# leak6 — Flag no payload do JWT do utilizador guest

| | |
|---|---|
| Tipo | infoleak |
| Alvo | `http://leak6.chal.deti:8015` |
| CWEs dados | CWE-200 (Exposure of Sensitive Information to an Unauthorized Actor) |
| Dicas dadas | "The badge you carry peel back the layers and read see what it carries" (dificuldade: medium) |
| Flag | submetida na plataforma |

## TL;DR (para o exame)

A app dá ao utilizador `guest` um JWT. Colar o token no jwt.io (ou fazer base64 da 2.ª parte):
a flag está no payload. Não é preciso forjar nem partir nada.

## Como reconhecer

- "The badge you carry" = o token ou cookie de sessão que o browser guarda.
- "peel back the layers and read" = descodificar (base64, JWT), não é preciso partir nada.
- "see what it carries" = o segredo está no conteúdo (payload) do token.
- CWE-200 = informação sensível exposta: o token é só codificado, não cifrado.

## Passo a passo

1. Hipótese: o token é um JWT → descodificar o payload.
2. Tirei o token do utilizador guest (F12 → Application/Storage → Cookies, ou o header
   `Set-Cookie`/`Authorization` no separador Network).
3. Colei o token no https://jwt.io → o payload descodificado tem a flag.

## Payload / exploit final

```bash
TOKEN='eyJ...'   # token do guest
echo "$TOKEN" | cut -d. -f2 | tr '_-' '/+' | base64 -d 2>/dev/null; echo
```
(ou jwt.io / CyberChef "JWT Decode")

## Porque funciona

Um JWT tem três partes `header.payload.assinatura`, codificadas em base64url. A assinatura só
impede que o token seja **alterado**; não esconde o conteúdo. O servidor pôs a flag numa claim do
payload, por isso qualquer utilizador que receba o token consegue lê-la.

## Correção

Não pôr segredos nem dados sensíveis no payload de um JWT (ou cookie): base64url não é cifra,
qualquer pessoa o lê. Guardar os dados no servidor e pôr no token só um id; se for mesmo preciso,
usar JWE (token cifrado).

## Becos sem saída / notas

- Se o jwt.io estiver bloqueado no exame, o `base64 -d` acima faz o mesmo.
- Se o JWT for preciso para *alterar* o role (ex.: guest → admin), aí já é outro chall: `alg:none`
  ou segredo HMAC fraco, ver [jwt](../../../../03-auth/jwt.md).

## Notas relacionadas

- [jwt](../../../../03-auth/jwt.md)
- [cyberchef](../../../../tools/cyberchef.md)
