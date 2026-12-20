# leak2 — Rota de debug escondida `/debug/env`

| | |
|---|---|
| Tipo | infoleak |
| Alvo | `http://leak2.chal.deti:8011` |
| CWEs dados | CWE-489 (Active Debug Code) |
| Dicas dadas | "There is a back room where the machine confesses the door has no key" (dificuldade: medium) |
| Flag | `flag{75a392119e3be30f3d21f966df44e1d7}` |

## TL;DR (para o exame)

Rota de debug esquecida e sem autenticação em `/debug/env`, que despeja as variáveis de ambiente
com a flag lá dentro. `/debug` sozinho dá 404, por isso é preciso fazer fuzz ao **segundo nível**:
`ffuf -u $T/debug/FUZZ -w common.txt`.

## Como reconhecer

- CWE-489 = rota ou funcionalidade de debug que ficou ativa em produção.
- "back room" = rota escondida, sem link na página. "the machine confesses" = despeja informação
  interna (env vars, config). "the door has no key" = não tem autenticação.
- A página inicial só mostra `App / Normal API service. status: /status`, e até a rota anunciada
  dá 404. A app esconde as rotas que importam.

## Passo a passo

1. Abri `/`: página HTML em branco com "Normal API service. status: /status".
2. `/status` → 404 (a rota anunciada nem existe).
3. Ver o código-fonte da página: nada, nem comentários.
4. Tentei `/swagger.json`, `/api-docs`, `/api/status`: tudo 404.
5. `/status?debug=1`: nada.
6. Fuzzing com SecLists `common.txt` em `/FUZZ`: nenhum resultado.
7. Pela dica e pelo CWE ("debug"), fiz fuzz por baixo de `/debug/` → encontrou `/debug/env`.
   ```bash
   export T=http://leak2.chal.deti:8011
   ffuf -u $T/debug/FUZZ -w /usr/share/seclists/Discovery/Web-Content/common.txt -mc all -fc 404
   ```
8. `/debug/env` devolve as variáveis de ambiente do processo, com a flag.

## Payload / exploit final

```bash
curl -s http://leak2.chal.deti:8011/debug/env | grep -o 'flag{[^}]*}'
```

## Porque funciona

Os developers deixaram em produção uma rota de diagnóstico que serializa `os.environ` (ou
equivalente) e a devolvem a quem a pedir. Não tem autenticação nem restrição de rede. A flag ou o
segredo está numa variável de ambiente, por isso aparece na resposta. Esconder a rota (sem link,
com `/debug` a dar 404) não é controlo de acesso.

## Correção

Remover as rotas e flags de debug dos builds de produção (ex.: `app.debug=False`, sem endpoints
`/debug/*`). Se forem precisas, pôr autenticação e restringir o acesso à rede interna. Nunca expor
variáveis de ambiente nem segredos.

## Becos sem saída / notas

- Adivinhar rotas à mão (`/swagger.json`, `/api-docs`, `/api/status`, `?debug=1`) não deu nada.
  É melhor fazer logo fuzzing com wordlist do que tentar uma a uma.
- SecLists `common.txt` só tem palavras de um nível. Como `/debug` sozinho dá 404, o fuzz de um
  nível nunca o mostra, e o `-recursion` do ffuf também não entra lá (só recursa em resultados
  encontrados).
- Fuzz a dois níveis sem saber o primeiro: duas keywords, todas as combinações (clusterbomb):
  ```bash
  ffuf -u $T/A/B -w wordlists/web/aev-paths.txt:A -w common.txt:B -mc all -fc 404
  ```
  O número de pedidos é |A| × |B|, por isso a primeira lista deve ser pequena (palavras tiradas da
  dica e do CWE: debug, admin, internal, api, dev…).
- A `wordlists/web/aev-paths.txt` do repo já tem `debug/env` e encontra-o num só fuzz.

## Notas relacionadas

- [debug-endpoints](../../../../02-info-leak/debug-endpoints.md)
- [ffuf](../../../../tools/ffuf.md)
