# Réplicas de treino (midterm 2026)

Apps Flask pequenas que imitam os **padrões** dos challs do midterm, para praticar o método em
casa. São adivinhadas a partir do write-up — não são os challs reais (nomes de campos, blocklist e
onde está a flag podem ser diferentes).

```bash
python -m venv .venv && .venv/bin/pip install flask requests     # Windows: .venv\Scripts\pip
```

| Réplica | Corre | Treina | Solução |
|---|---|---|---|
| `mt3_loans.py` | `python mt3_loans.py` → http://127.0.0.1:5003/ | "Unknown user."/"Bad password.", `manager' -- -` que **não** entra, forjar a linha com UNION, UNION na pesquisa `LIKE`, `--dump-all` | [mt3](../mt3-loans/README.md) |
| `mt4_noticeboard.py` | `FLAG_FILE=/tmp/flag python mt4_noticeboard.py` → http://127.0.0.1:5004/ (criar `/tmp/flag` antes) | SSTI guardado, distinguir filtro vs erro, blocklist (`popen`, `read`, `open`, `builtins`, `import`, `config`, `flag`, `\x`…), `%`-encoding que passa porque a app descodifica depois | [mt4](../mt4-opsmonitor/README.md) |

Tenta primeiro **sem** abrir o código nem o playbook; usa só [10-is-it-vulnerable](../../../00-start/10-is-it-vulnerable.md)
e os scripts. Depois compara.
