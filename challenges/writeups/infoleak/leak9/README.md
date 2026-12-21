# leak9 — Flag num comentário HTML da página

| | |
|---|---|
| Tipo | infoleak |
| Alvo | `http://leak9.chal.deti:8018` |
| CWEs dados | CWE-200 (Exposure of Sensitive Information to an Unauthorized Actor) |
| Dicas dadas | "What you see is less the page keeps its private thoughts read between the lines" (dificuldade: introductory) |
| Flag | submetida na plataforma |

## TL;DR (para o exame)

A flag está num comentário HTML (`<!-- ... -->`) em `/`. Não aparece na página renderizada, só no
código-fonte: `view-source:` ou `curl` + `grep`.

## Como reconhecer

- "What you see is less" = a página mostra menos do que o HTML tem → ver o código-fonte.
- "the page keeps its private thoughts" = notas do programador → comentários HTML.
- "read between the lines" = o que está escondido entre as linhas do HTML.
- CWE-200 = informação sensível enviada ao cliente, só que invisível no browser.

## Passo a passo

1. Abrir `/` → página normal, sem nada de especial à vista.
2. Ver o código-fonte: `Ctrl+U` (view-source) ou:
   ```bash
   curl -s http://leak9.chal.deti:8018/
   ```
3. Num comentário `<!-- ... -->` está a flag.

## Payload / exploit final

```bash
export T=http://leak9.chal.deti:8018
curl -s $T | grep -o 'flag{[^}]*}'
# todos os comentários, incluindo os de várias linhas:
curl -s $T | python3 -c "import re,sys;[print(m) for m in re.findall(r'<!--(.*?)-->',sys.stdin.read(),re.S)]"
```

## Porque funciona

O servidor envia o HTML inteiro, comentários incluídos, a quem pedir a página. O browser só não
os mostra. Tudo o que vai no HTML (comentários, `<input type="hidden">`, `data-*`, scripts) está
nas mãos do cliente.

## Correção

Não pôr segredos, credenciais ou notas internas no HTML enviado ao cliente. Retirar os
comentários no build/deploy (minificação, comentários de template do lado do servidor, como
`{# #}` em Jinja, que nunca chegam ao browser) e rever o HTML final antes de ir para produção.

## Becos sem saída / notas

- Usar `view-source:`/`curl`, não o separador Elements das DevTools: o JavaScript pode ter
  removido nós e o Elements mostra o DOM atual, não o HTML que veio do servidor.
- Se `/` não tiver nada, ver os comentários das outras páginas, dos `.js` e dos `.css`
  (`python scripts/recon/crawl.py $T` mostra os comentários do site todo).

## Notas relacionadas

- [source-comments](../../../../02-info-leak/source-comments.md)
- [js-secrets](../../../../02-info-leak/js-secrets.md)
