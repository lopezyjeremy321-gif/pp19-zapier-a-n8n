---
title: "Zapier to n8n migration for small businesses | Jeiperd"
description: "Demo case: savings calculator, Zap inventory, hardened server and human approval before anything reaches customers. $500–2,000. See if it pays off."
url: "https://pp19-zapier-a-n8n.vercel.app/"
lang: "en"
updated: "2026-12-04"
---

# Zapier to self-hosted n8n migration on a hardened server

A demo case: I move your Zaps to self-hosted n8n with a hardened server, encrypted backups and human approval before anything goes to customers. And I tell you honestly when it is not worth it.

Calculate your savings[Book 15 minutes](https://cal.com/viralclip-studio/15min)

## Is it worth it for you?

###

## Demo inventory: 12 Zaps, 1,968 tasks a month

Fictional hardware store. Zapier counts each action as a task (filters and triggers do not); self-hosted n8n has no task limit.

| Zap | What it does | Tasks/mo | n8n nodes | Equivalence |
| Z01 | Formulario web → contacto en CRM | 360 | Typeform Trigger → Set / Code → HubSpot | direct |
| Z02 | Pedido de la tienda → hoja de ventas | 620 | Shopify Trigger → Google Sheets | direct |
| Z03 | Factura pagada → aviso en Slack | 240 | Webhook (QuickBooks webhooks) → Slack | via webhook/HTTP |
| Z04 | Cliente nuevo → correo de bienvenida | 150 | Shopify Trigger → Wait (aprobación humana por enlace) → Gmail | direct approval |
| Z05 | Inventario bajo → alerta interna | 60 | Schedule Trigger → Google Sheets → IF → Slack | direct |
| Z06 | Resumen diario de ventas → correo al dueño | 90 | Schedule Trigger → Google Sheets → Set / Code → Gmail | direct |
| Z07 | Stock bajo mínimo → orden de compra al proveedor | 45 | Google Sheets Trigger → IF → Wait (aprobación humana por enlace) → Gmail | direct approval |
| Z08 | Entrega agendada → SMS al cliente | 210 | Google Calendar Trigger → Wait (aprobación humana por enlace) → Twilio | direct approval |
| Z09 | Reseña nueva en Google → aviso en Slack | 25 | Schedule + HTTP Request (API de Business Profile) → Slack | no node: API |
| Z10 | Reembolso → hoja + Slack | 36 | Shopify Trigger → Google Sheets → Slack | direct |
| Z11 | Factura de proveedor por correo → Drive + hoja | 120 | Gmail Trigger → Google Drive → Google Sheets | direct |
| Z12 | Copia semanal de las hojas → Drive | 12 | Schedule Trigger → Google Sheets → Set / Code → Google Drive | direct |

## Hardened server, not just “n8n installed”

- Non-root sudo user; SSH key-only access
- No root or password SSH logins
- Firewall: only 22, 80 and 443
- fail2ban against SSH brute force
- Automatic security updates
- Automatic HTTPS with Caddy; n8n never exposed directly
- Pinned n8n and Postgres versions; update after testing
- Daily encrypted (age) off-server backups, 30 days
- Monthly restore test into a throwaway database
- Human approval before sending to customers or suppliers
- Alert workflow: any error notifies the owner
- Secrets in the server's .env, never in the repo

## Measured

-

13/13

flows with structure and logic verified (Node)

-

12/12

flows tested end to end in real n8n

-

8/8

server scripts: syntax and dry run

-

0

accessibility violations (axe)

Each flow's logic runs in automated tests; the end-to-end test in real n8n (webhook → approval → send, rejection and error alert) runs with Docker. Results: verificacion/ in the repo.

## How the switch works

- Inventory and quote from your Zapier task history.
- Server hardened and n8n installed; flows rebuilt and tested with sample data.
- One week in parallel: both run, n8n only in draft/approval mode.
- Switch over one Zap at a time; Zapier stays paused, not deleted, for 30 days (rollback = turn it back on).

## License

n8n is under the Sustainable Use License: it may be used for a business's internal purposes, but not resold as a hosted service. That is why each client gets their own instance on their own server and account; I install and maintain it as a contractor. [License text](https://docs.n8n.io/sustainable-use-license/)

## Pricing

-

### Migration

$500–2,000

Depends on the number of Zaps; includes 30 days of fixes.

-

### Optional maintenance

from $49/mo

Updates, backup checks and monitoring. No “lifetime support”: n8n changes several times a year.

## Frequently asked questions

### How much does it cost to migrate from Zapier to self-hosted n8n?

The migration is $500 to $2,000 one-time, depending on the number of Zaps, and includes 30 days of fixes. Optional maintenance starts at $49 a month.

### How much does a server for self-hosted n8n cost per month?

A 2 vCPU / 4 GB VPS usually costs $6 to $12 a month. The calculator on the page compares that with your Zapier bill.

### Can I go back to Zapier if something fails after switching to n8n?

Yes. Zaps are switched one at a time after a week running in parallel, and Zapier stays paused, not deleted, for 30 days, so rolling back means turning it back on.

### Does self-hosted n8n have task limits like Zapier?

No, self-hosted n8n has no task limit. Zapier counts each action as a task; filters and triggers do not count.

### Can a contractor host n8n for my business under the Sustainable Use License?

The license allows use for a business's internal purposes but not reselling n8n as a hosted service. That is why each client gets their own instance on their own server and account, installed and maintained by a contractor.

### What security comes with the n8n server, beyond just installing n8n?

Key-only SSH with no root logins, a firewall open only on 22, 80 and 443, fail2ban, automatic security updates and HTTPS with Caddy. Backups are daily, encrypted and off-server for 30 days, with a monthly restore test.

### When is migrating from Zapier to n8n not worth it?

With a low Zapier bill plus a maintenance plan, self-hosted n8n can cost more. The calculator says so plainly: for the demo client's $103.50 bill, the first year with $49 maintenance came out $242 more expensive than Zapier.

### How many months does it take for an n8n migration to pay for itself?

It depends on your bill. In the demo, an $800 migration with no maintenance paid back in 8.4 months on a $103.50 bill; with a $400 monthly bill it pays back in about 5 months.

### How does the Zapier vs n8n savings calculator work?

You enter your monthly Zapier bill, the server cost, the maintenance plan (none, $49 or $99) and the one-time migration price, and it shows whether and when the switch pays off.

### What counts as a task in Zapier billing?

Zapier counts each action step that runs as a task; triggers and filters do not count. The inventory adds up your tasks per month from the task history.

### What do I need to give you to quote a Zapier migration?

Your Zapier invoice and read access to the task history so the inventory can count tasks per month and map each Zap to n8n nodes. The quote comes from that inventory.

### What accesses do you need for the migration itself?

Written authorization plus access to Zapier task history, the accounts of the connected apps, the VPS provider account in your name and your domain.

### Who owns the n8n server and the workflows after the migration?

You do. The server, domain, app accounts and n8n instance are in your name, and the keys (.env, encryption key, backup private key) are handed over to you.

### Can every Zap be rebuilt in n8n with a native node?

Most can. In the demo, 10 of 12 Zaps had a direct node (3 of them with an added approval step), the paid-invoice alert used QuickBooks webhooks, and the Google review alert needed an HTTP request to the Business Profile API because there is no node.

### Which apps were in the demo Zap inventory?

Typeform, HubSpot, Shopify, Google Sheets, QuickBooks webhooks, Slack, Gmail, Google Calendar, Twilio, Google Drive and the Google Business Profile API, across 12 Zaps of a fictional hardware store.

### What is the human approval step before n8n sends emails or SMS to customers?

Workflows that send to customers or suppliers pause on a Wait node until a person approves through a link; rejecting blocks the send. In the demo this covers the welcome email, purchase orders and delivery SMS.

### Can I turn off human approval for a workflow that sends to customers?

Yes, but only if you ask in writing for that specific workflow. By default, every workflow that messages third parties needs a person's approval.

### How will I find out if an n8n workflow fails?

An alert workflow built on the Error Trigger is set as the error workflow for all flows, so any error notifies the owner. The end-to-end test checks that an error fires the alert.

### How were the migrated n8n workflows tested?

Each step's logic runs with sample data in automated tests (13 of 13), and an end-to-end test in real n8n with Postgres covered webhook, approval, send, rejection and error alert (12 of 12).

### How long does a Zapier to n8n migration take from start to cutover?

The runbook plans inventory on day 1, the server on day 2, workflows on days 3 to 6 and a week in parallel after that, with Zaps switched one at a time. The 30 days of fixes start at cutover.

### What happens during the week Zapier and n8n run in parallel?

Both systems run for 7 days; in n8n, workflows that send to third parties stay in approval mode, and results are compared with Zapier every day before each Zap is switched.

### When should I cancel my Zapier subscription after moving to n8n?

After everything has worked for 30 days following cutover. Until then Zapier stays paused, not deleted, so you can roll back.

### What do I receive at the end of the migration?

Server and app accesses, the .env stored in your password manager, the migration runbook and the test report.

### How is the migration payment split?

Under the contract template, 50% is paid at the start and 50% at cutover. Maintenance afterwards is optional and month to month.

### What does the optional n8n maintenance plan include?

Updates, backup checks and monitoring, from $49 a month. There is no lifetime support because n8n changes several times a year.

### What if I skip maintenance and a major n8n update comes out?

Major updates outside a maintenance plan are quoted separately. Versions are pinned, so the server does not update itself without testing.

### Why pin the n8n version instead of using the latest tag?

Production should not update itself. n8n and Postgres versions are pinned, and updates are applied after testing; the demo uses n8n 3.4.1 with Postgres 17.

### Which VPS size is enough for self-hosted n8n for a small business?

The page uses a 2 vCPU / 4 GB VPS as the reference, which usually costs $6 to $12 a month. The server goes in your own provider account.

### Which operating system and stack does the n8n server use?

Ubuntu 24.04 on the VPS, with Docker Compose running n8n, Postgres and Caddy. n8n is reachable only through Caddy, never exposed directly.

### How are n8n backups encrypted, and who holds the key?

Backups are encrypted with age. The server only has the public key and the private key stays off the server with you, so stealing a backup is not enough to read it.

### Where are the n8n backups stored?

Off the server, in storage in your name with a different provider, synced with rclone. They are kept for 30 days.

### How do you know the n8n backups actually restore?

Once a month the latest backup is restored into a throwaway database and the restored workflows are counted.

### What happens if I lose the n8n encryption key?

Without the N8N_ENCRYPTION_KEY, the credentials stored in n8n cannot be read. That is why it is saved in your password manager.

### Where are API keys and passwords stored on the n8n server?

Secrets live in the server's .env and in n8n's credential store, never in files in the repo.

### Why only key-based SSH and no root login on the server?

Password logins can be brute-forced, and direct root access gives an attacker full control. Access is through a non-root sudo user with an SSH key, and fail2ban blocks repeated attempts.

### Why does the server need Caddy in front of n8n?

Caddy gets and renews HTTPS certificates automatically and keeps n8n on Docker's internal network, so n8n is never exposed directly to the internet.

### How is the server hardening checked before go-live?

An audit script checks the setup after installation, and the hardening script can run first in dry-run mode. All 8 server scripts passed syntax checks and a dry run.

### Can I resell automations built on n8n to my own customers?

That falls outside internal business use under the Sustainable Use License, so a commercial license is reviewed with n8n before starting. This is not legal advice.

### Will you host my n8n on a shared server with other clients?

No. Each client gets their own instance on their own server and account; one shared server for several clients would mean offering n8n as a hosted service.

### Is n8n open source?

n8n is source-available under the Sustainable Use License, not a classic open-source license. This repo's own code is MIT; n8n keeps its own license.

### What is the liability limit in the migration contract?

In the contract template, total liability is capped at what the client paid in the 3 months before the claim, with no indirect damages. It is a template, not legal advice.

### What if the n8n server itself goes down after the switch?

The latest backup is restored following the restore-test procedure, or you go back to Zapier, which stays intact for 30 days.

### Is Ferretería Los Alcarrizos a real client?

No. It is a fictional hardware store; its $103.50 Zapier bill and its task volumes are invented for the example.

### How many tasks a month did the demo inventory have?

1,968 tasks a month across 12 Zaps, with the store-order-to-sales-sheet Zap the largest at 620.

### Does n8n support a Shopify order to Google Sheets workflow like Zapier?

Yes. In the demo inventory, the Shopify order to sales sheet Zap maps directly to a Shopify Trigger and a Google Sheets node.

### Can n8n run scheduled jobs like a daily sales summary email?

Yes. The demo uses a Schedule Trigger for the daily sales summary, the low-inventory alert and the weekly copy of the sheets to Drive.

### Can I try the migration code myself?

Yes. The repo is public under MIT, with the inventory, workflow generator, server scripts and tests; the end-to-end test in real n8n needs Docker.

### Is the Zapier to n8n landing page accessible?

Yes. axe found 0 accessibility violations in English and Spanish, in light and dark mode.

### How do I book a call about moving off Zapier?

Use the Book 15 minutes button on the page, or write to jeremy@jeiperdservices.com or on WhatsApp.

### Do you offer the migration in Spanish?

Yes. The page and the repo docs are in English and Spanish, and Jeremy López works from the Dominican Republic.
