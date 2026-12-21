# leak8 — `robots.txt` revela uma rota escondida com a flag

| | |
|---|---|
| Tipo | infoleak |
| Alvo | `http://leak8.chal.deti:8017` |
| CWEs dados | CWE-200 (Exposure of Sensitive Information to an Unauthorized Actor) |
| Dicas dadas | "Crawlers must obey a list of doors not to touch and find the list first" (dificuldade: easy) |
| Flag | `flag{70d7874ef9f8714a4e0745cb84f9d0d5}` |

## TL;DR (para o exame)

`/robots.txt` tem um `Disallow:` com uma rota escondida. Abrir essa rota → flag.

## Como reconhecer

- "Crawlers" = bots dos motores de busca → o ficheiro feito para eles é o `robots.txt`.
- "a list of doors not to touch" = a lista de `Disallow:` (rotas que os crawlers não devem visitar).
- "find the list first" = ir buscar o `/robots.txt` antes de tudo.
- CWE-200 = o próprio ficheiro expõe o caminho que devia ficar secreto.

## Passo a passo

1. `/` → nada de útil à vista.
2. Ler a lista para os crawlers:
   ```bash
   curl -s http://leak8.chal.deti:8017/robots.txt
   ```
   → `User-agent: *` + `Disallow: <rota escondida>`.
3. Abrir a rota do `Disallow:` → a resposta tem a flag.
   ```bash
   curl -s http://leak8.chal.deti:8017/<rota escondida> | grep -o 'flag{[^}]*}'
   ```

## Payload / exploit final

```bash
export T=http://leak8.chal.deti:8017
curl -s $T/robots.txt
# seguir todas as entradas Disallow/Allow de uma vez:
curl -s $T/robots.txt | awk '/^(Dis)?[Aa]llow:/{print $2}' | while read p; do
  echo "== $p"; curl -s "$T$p" | grep -o 'flag{[^}]*}'
done
```
Ou com o script do repo: `python scripts/recon/robots_follow.py $T`.

## Porque funciona

O `robots.txt` é só um pedido de cortesia aos crawlers, não é controlo de acesso. O servidor
serve a rota a qualquer pessoa; ao pô-la no `Disallow:`, o programador está a anunciar
publicamente exatamente o que queria esconder.

## Correção

Nunca usar o `robots.txt` para esconder conteúdo sensível. Proteger a rota com autenticação e
autorização no servidor (ou removê-la de produção). O `robots.txt` só deve conter caminhos cuja
existência pode ser pública.

## Becos sem saída / notas

- Em qualquer chall com dica sobre "crawlers", "bots", "spiders" ou "search engines" → `robots.txt`
  logo, e depois `sitemap.xml` e `/.well-known/security.txt`.
- Se a rota do `Disallow:` for uma pasta, ver se há listagem de diretório ou fazer fuzz dentro dela.

## Notas relacionadas

- [robots-sitemap](../../../../02-info-leak/robots-sitemap.md)
- [directory-listing](../../../../02-info-leak/directory-listing.md)
- [content-discovery](../../../../01-recon/content-discovery.md)
