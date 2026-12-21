# Path: non-HTTP services

Use when: the card gives `host:port` that isn't a website, says udp/snmp/redis/network, or a leak
names a service + password. Category: [09-network](../09-network/README.md).

## 1. What is listening?
```bash
nmap -sV -p- --min-rate 3000 <host>              # TCP, all ports
sudo nmap -sU --top-ports 50 <host>              # UDP (161 SNMP!) — also the port from the card/leak
nc -v <host> <port>                               # then press Enter: banner / prompt?
```
| You see | Go |
|---|---|
| port from a leak (`dl-edge01:10161`, `6379`) | that service's row in §2, with the leaked secret |
| HTTP on an odd port | it's a website → [README §2](README.md#2-first-look-at-the-url-5-min-same-every-time) |
| a prompt / menu over `nc` + a binary in the handout | [pwn](pwn.md) |
| banner with a version | [06-cve-research](../00-start/06-cve-research.md) |
| UDP shows `open\|filtered` | UDP is silent: test with the real protocol (§2) before concluding |

## 2. Per service
| Service | Probe | You see → next |
|---|---|---|
| **SNMP** (udp 161 or odd) | `snmpwalk -v2c -c public <host>:<port> 1.3.6.1.2.1.1` | `sysDescr` → walk all: `snmpwalk -v2c -c public <host>:<port> 1` (the default walk skips `1.3.6.1.4.1`, the private tree) or `python scripts/network/snmp_walk.py <host>:<port> -c public` → grep flag in sysContact/sysLocation/processes/extend (snmp1). `Timeout` → try looted community, `private`, `-v1`, the right port ([snmp](../09-network/snmp.md)) |
| **Redis** (6379) | `printf 'PING\r\n' \| nc -w3 <host> 6379` | `+PONG` = no auth; `-NOAUTH` = need the password from a leak → `python scripts/network/redis_client.py <host>:6379 -a '<pw>' --info` then `--dump` (every key, every DB), or `redis-cli -h <host> -a '<pw>'` → `INFO keyspace`, `SELECT n`, `KEYS *`, `TYPE k`, `GET k` / `HGETALL k` / `LRANGE k 0 -1` (mt1). Nothing in keys → write access RCE ([redis §5](../09-network/redis.md#5-write-access--rce-if-reading-keys-gave-no-flag)) |
| FTP (21) | `ftp <host>` user `anonymous` | in → `ls -la`, `get` everything; version vsftpd 2.3.4 → backdoor |
| SSH (22) | `ssh <user>@<host>` with every leaked password | in → `cat /flag*`, [privesc](../11-post-exploitation/privesc-basics.md) |
| MySQL/Postgres (3306/5432) | `mysql -h <host> -u root` (empty), leaked creds | `SHOW DATABASES;` → dump like [sqli §6](sqli.md#6-dump-everything-where-the-exam-was-lost) |
| SMB (445) | `smbclient -L //<host> -N` | shares → `get` files |
| DNS (53) | `dig axfr @<host> <domain>` | hostnames → vhosts |
| MongoDB (27017) | `mongosh <host>` | no auth → `show dbs` |
| custom TCP | `nc <host> <port>` | read the protocol; try `help`, `?`, long input (crash = [pwn](pwn.md)) |

## 3. Creds that don't work
Wrong password **now** but right in the leak → the instance regenerates it per start: fetch the
leak again (mt1). Still nothing → try them on every other service and web login ([next.md](next.md#credentials--a-secret)).
