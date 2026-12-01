# Zapier → self-hosted n8n (PP19) · hardened server, honest numbers

Moves Zaps to n8n on the client's own server: inventory with monthly tasks and node equivalences, 12 rebuilt flows, **human approval** before anything goes to customers or suppliers, an **error alert** workflow, a **hardened** server (firewall, SSH key-only, fail2ban, automatic updates, HTTPS) and **encrypted off-server backups with a restore test**. Includes a calculator that says when migrating is **not** worth it.

Site: https://pp19-zapier-a-n8n.vercel.app/

| Check | Result |
|---|---|
| 13 flows: structure + each step's code executed with sample data (Node) | 13/13 |
| End-to-end test in **real n8n 3.4.1** + Postgres 17 (webhook → approval → send) | **12/12** |
| Nothing sent before approval · rejection blocks · errors alert · idle flows stop | yes · yes · yes · yes |
| Server scripts (syntax + dry run on Ubuntu/WSL) | 8/8 |
| Calculator verdicts (4 bills) | 4/4 |
| Accessibility (axe) | 0 violations |
| Unit tests | 10/10 |

Demo client is fictional. n8n is under the Sustainable Use License: each client gets their own instance.

Author: Jeremy López · Jeiperd Solutions · Español: [README.md](README.md) · MIT License (this repo)
