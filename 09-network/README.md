# 09 — Network services

> **Decision tree (probe → what you see → next):** [paths/network](../paths/network.md)

Scan first: [port-scanning](../01-recon/port-scanning.md). Then per service:

| Port | Service | First checks |
|---|---|---|
| 161/udp (or odd UDP port) | SNMP | community `public`/`private`/**looted** → walk → [snmp](snmp.md) |
| 21 | FTP | `ftp host` → `anonymous`/`anonymous`; `nmap --script ftp-anon`; version (vsftpd 2.3.4 backdoor) |
| 22 | SSH | banner version; creds found elsewhere; `hydra -l user -P list ssh://host` |
| 23 | Telnet | cleartext; default creds |
| 25 | SMTP | `nc host 25` banner; `VRFY root` / `EXPN` user enumeration (`smtp-user-enum`) |
| 53 | DNS | `dig axfr @host domain` (zone transfer leaks all hostnames) |
| 80/443 | HTTP | the rest of this repo |
| 139/445 | SMB | `smbclient -L //host -N`, `enum4linux -a host`, null session shares |
| 3306 / 5432 | MySQL / Postgres | `mysql -h host -u root` (empty pw), creds from configs |
| 6379 | Redis | `PING` → `+PONG`/`-NOAUTH`; `AUTH <leaked pw>` → `INFO keyspace`, `SCAN`, `TYPE`+read → [redis](redis.md) |
| 27017 | MongoDB | `mongosh host` no auth |
| 2049 | NFS | `showmount -e host` → mount exports |
| odd port | custom | `nc host port`, read banner/prompt; binary? → [10-pwn](../10-pwn/README.md) |

Banner → version → [06-cve-research](../00-start/06-cve-research.md).
Legacy cleartext services (Telnet, FTP, SNMPv1/v2c) are themselves findings (deck).

## Credentials you found → try them on every service
A password in a `.env`, backup or shell history is rarely for one thing only. For each secret:
the service it names (Redis, SNMP, DB), then the web logins, the admin vhost, SSH. Hostnames and
ports in the same file (`dl-edge01:10161`, `admin.<chall>`) tell you **where** to use it.
Midterm example: [mt1 Perimeter](../challenges/midterm-2026/mt1-perimeter/README.md).
