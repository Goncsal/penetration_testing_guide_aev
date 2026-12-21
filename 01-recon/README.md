# 01 — Recon & enumeration

> **Decision tree (probe → what you see → next):** [paths/recon-leak](../paths/recon-leak.md)

Goal: know **what runs**, **what version**, and **every reachable path/parameter** before attacking.

| Step | Note |
|---|---|
| Which ports/services? | [port-scanning.md](port-scanning.md) |
| What stack/version? (headers, cookies, banners, OS) | [fingerprinting.md](fingerprinting.md) |
| Which paths/files exist? | [content-discovery.md](content-discovery.md) |
| Hidden parameters / API routes? | [parameter-discovery.md](parameter-discovery.md) |
| Other virtual hosts / subdomains? | [vhosts.md](vhosts.md) |
| Crawl the app + read JS | [crawling.md](crawling.md) |

Found something? → [00-start/02-what-vuln-is-it.md](../00-start/02-what-vuln-is-it.md)
