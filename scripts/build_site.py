"""Sitio: / (EN) y /es/ (ES). /zapier-to-n8n y /es/migrar-zapier-a-n8n redirigen ahí (vercel.json).
Uso: python scripts/build_site.py (tras scripts/verify.py para mostrar las cifras medidas)."""
import json
import shutil
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from migra.inventory import plan  # noqa: E402

SITE = ROOT / "site"
BASE = "https://pp19-zapier-a-n8n.vercel.app"
CAL = "https://cal.com/viralclip-studio/15min"
INV = json.loads((ROOT / "lab" / "zaps.json").read_text(encoding="utf-8"))
PLAN = plan(INV)
RES_P = ROOT / "verificacion" / "resultados.json"
RES = json.loads(RES_P.read_text(encoding="utf-8")) if RES_P.exists() else {}
EQ = {"en": {"directo": "direct", "via_http": "via webhook/HTTP", "sin_equivalente": "no node: API"}, "es": {"directo": "directo", "via_http": "vía webhook/HTTP", "sin_equivalente": "sin nodo: API"}}


def page(lang):
    es = lang == "es"
    s = RES.get("summary", {})
    l2 = s.get("n8n_real")
    measured = [
        (s.get("flows_logic", "—"), "flujos con estructura y lógica verificadas (Node)" if es else "flows with structure and logic verified (Node)"),
        (l2 or ("pendiente" if es else "pending"), "flujos probados de punta a punta en n8n real" if es else "flows tested end to end in real n8n"),
        (s.get("scripts", "—"), "scripts del servidor: sintaxis y simulación" if es else "server scripts: syntax and dry run"),
        (s.get("axe", "—"), "violaciones de accesibilidad (axe)" if es else "accessibility violations (axe)"),
    ]
    met = "".join(f'<li class="card"><div class="n">{escape(str(a))}</div><p>{escape(b)}</p></li>' for a, b in measured)
    rows = "".join(
        f'<tr><th scope="row">{z["id"]}</th><td>{escape(z["title"])}</td><td class="num">{z["tasks_per_month"]:,}</td>'
        f'<td>{escape(" → ".join(n["to"] for n in z["nodes"]))}</td><td><span class="pill {z["equivalence"]}">{EQ[lang][z["equivalence"]]}</span>'
        + (f' <span class="pill approval">{"aprobación" if es else "approval"}</span>' if z["needs_approval"] else "") + "</td></tr>"
        for z in PLAN["zaps"])
    hard = (["Usuario sin root con sudo; acceso solo con llave SSH", "SSH sin root ni contraseñas", "Firewall: solo 22, 80 y 443",
             "fail2ban contra fuerza bruta en SSH", "Actualizaciones de seguridad automáticas", "HTTPS automático con Caddy; n8n nunca expuesto directo",
             "n8n y Postgres en versiones fijas; actualizar tras probar", "Copias diarias cifradas (age) fuera del servidor, 30 días",
             "Prueba de restauración mensual en una base desechable", "Aprobación humana antes de enviar a clientes o proveedores",
             "Flujo de alertas: cualquier error avisa al responsable", "Secretos en .env del servidor, nunca en el repositorio"] if es else
            ["Non-root sudo user; SSH key-only access", "No root or password SSH logins", "Firewall: only 22, 80 and 443",
             "fail2ban against SSH brute force", "Automatic security updates", "Automatic HTTPS with Caddy; n8n never exposed directly",
             "Pinned n8n and Postgres versions; update after testing", "Daily encrypted (age) off-server backups, 30 days",
             "Monthly restore test into a throwaway database", "Human approval before sending to customers or suppliers",
             "Alert workflow: any error notifies the owner", "Secrets in the server's .env, never in the repo"])
    hl = "".join(f"<li>{escape(h)}</li>" for h in hard)
    t = lambda e, s_: s_ if es else e
    body = f"""
<div class="hero"><h1>{t("Zapier to self-hosted n8n migration on a hardened server", "Migración de Zapier a n8n autoalojado en un servidor endurecido")}</h1>
<p class="lede">{t("A demo case: I move your Zaps to self-hosted n8n with a hardened server, encrypted backups and human approval before anything goes to customers. And I tell you honestly when it is not worth it.", "Caso demo: paso tus Zaps a n8n autoalojado con un servidor endurecido, copias cifradas y aprobación humana antes de que algo salga a tus clientes. Y te digo con números cuándo no te conviene.")}</p>
<div class="actions"><a class="btn" href="#calculadora">{t("Calculate your savings", "Calcula tu ahorro")}</a><a class="btn ghost" href="{CAL}">{t("Book 15 minutes", "Agenda 15 minutos")}</a></div></div>
<section aria-labelledby="calc-h" id="calculadora"><h2 id="calc-h">{t("Is it worth it for you?", "¿Te conviene?")}</h2>
<div class="calc"><form id="calc" novalidate>
<div class="field"><label for="zapier">{t("Your Zapier bill per month (USD)", "Tu factura de Zapier al mes (USD)")}</label><input id="zapier" type="number" min="0" step="1" value="{INV["zapier_monthly_bill_usd"]}" inputmode="decimal"><p class="hint">{t("From your invoice. Demo client: $103.50.", "Sale de tu factura. Cliente demo: $103,50.")}</p></div>
<div class="field"><label for="vps">{t("Server per month (USD)", "Servidor al mes (USD)")}</label><input id="vps" type="number" min="0" step="1" value="8" inputmode="decimal"><p class="hint">{t("A 2 vCPU / 4 GB VPS usually costs $6–12.", "Un VPS de 2 vCPU / 4 GB suele costar $6–12.")}</p></div>
<div class="field"><label for="care">{t("Maintenance plan per month (USD)", "Plan de mantenimiento al mes (USD)")}</label><select id="care"><option value="0">{t("None (30 days of fixes included)", "Ninguno (30 días de correcciones incluidos)")}</option><option value="49">$49</option><option value="99">$99</option></select></div>
<div class="field"><label for="migration">{t("One-time migration (USD)", "Migración, pago único (USD)")}</label><input id="migration" type="number" min="0" step="50" value="800" inputmode="decimal"></div>
</form>
<div class="verdict" id="verdict" role="status" aria-live="polite"><span class="tag" id="v-tag"></span><h3 id="v-text"></h3><dl id="v-rows"></dl></div></div></section>
<section aria-labelledby="inv-h"><h2 id="inv-h">{t("Demo inventory: 12 Zaps, " + f"{PLAN['total_tasks_per_month']:,}" + " tasks a month", "Inventario demo: 12 Zaps, " + f"{PLAN['total_tasks_per_month']:,}" + " tareas al mes")}</h2>
<p>{t("Fictional hardware store. Zapier counts each action as a task (filters and triggers do not); self-hosted n8n has no task limit.", "Ferretería ficticia. Zapier cuenta cada acción como tarea (los filtros y disparadores no); n8n autoalojado no tiene límite de tareas.")}</p>
<div class="table-wrap" tabindex="0" role="region" aria-label="{t("Zap inventory table", "Tabla del inventario de Zaps")}"><table><thead><tr><th scope="col">Zap</th><th scope="col">{t("What it does", "Qué hace")}</th><th scope="col">{t("Tasks/mo", "Tareas/mes")}</th><th scope="col">{t("n8n nodes", "Nodos en n8n")}</th><th scope="col">{t("Equivalence", "Equivalencia")}</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section aria-labelledby="hd-h"><h2 id="hd-h">{t("Hardened server, not just “n8n installed”", "Servidor endurecido, no solo «n8n instalado»")}</h2><ul class="checklist">{hl}</ul></section>
<section aria-labelledby="mt-h"><h2 id="mt-h">{t("Measured", "Medido")}</h2><ul class="cards">{met}</ul>
<p class="note">{t("Each flow's logic runs in automated tests; the end-to-end test in real n8n (webhook → approval → send, rejection and error alert) runs with Docker. Results: verificacion/ in the repo.", "La lógica de cada flujo se ejecuta en pruebas automáticas; la prueba de punta a punta en n8n real (webhook → aprobación → envío, rechazo y alerta de error) corre con Docker. Resultados: verificacion/ en el repositorio.")}</p></section>
<section aria-labelledby="rb-h"><h2 id="rb-h">{t("How the switch works", "Cómo se hace el cambio")}</h2><ol>
<li>{t("Inventory and quote from your Zapier task history.", "Inventario y presupuesto a partir de tu historial de tareas de Zapier.")}</li>
<li>{t("Server hardened and n8n installed; flows rebuilt and tested with sample data.", "Servidor endurecido e n8n instalado; flujos reconstruidos y probados con datos de ejemplo.")}</li>
<li>{t("One week in parallel: both run, n8n only in draft/approval mode.", "Una semana en paralelo: ambos corren, n8n solo en modo borrador/aprobación.")}</li>
<li>{t("Switch over one Zap at a time; Zapier stays paused, not deleted, for 30 days (rollback = turn it back on).", "Cambio Zap por Zap; Zapier queda en pausa, no borrado, 30 días (volver atrás = encenderlo).")}</li></ol></section>
<section aria-labelledby="lic-h"><h2 id="lic-h">{t("License", "Licencia")}</h2><p class="note">{t("n8n is under the Sustainable Use License: it may be used for a business's internal purposes, but not resold as a hosted service. That is why each client gets their own instance on their own server and account; I install and maintain it as a contractor.", "n8n usa la Sustainable Use License: se puede usar para fines internos de un negocio, pero no revender como servicio alojado. Por eso cada cliente tiene su propia instancia en su servidor y su cuenta; yo la instalo y la mantengo como contratista.")} <a href="https://docs.n8n.io/sustainable-use-license/">{t("License text", "Texto de la licencia")}</a></p></section>
<section aria-labelledby="pr-h"><h2 id="pr-h">{t("Pricing", "Precio")}</h2><ul class="cards"><li class="card"><h3>{t("Migration", "Migración")}</h3><div class="n">$500–2,000</div><p>{t("Depends on the number of Zaps; includes 30 days of fixes.", "Según el número de Zaps; incluye 30 días de correcciones.")}</p></li>
<li class="card"><h3>{t("Optional maintenance", "Mantenimiento opcional")}</h3><div class="n">{t("from", "desde")} $49/{t("mo", "mes")}</div><p>{t("Updates, backup checks and monitoring. No “lifetime support”: n8n changes several times a year.", "Actualizaciones, revisión de copias y monitoreo. Sin «soporte de por vida»: n8n cambia varias veces al año.")}</p></li></ul></section>"""
    path, alt = ("/es/", "/") if es else ("/", "/es/")
    title = "Migrar de Zapier a n8n autoalojado, con servidor endurecido" if es else "Zapier to self-hosted n8n migration, on a hardened server"
    desc = "Calculadora de ahorro, inventario de Zaps, servidor endurecido y aprobación humana." if es else "Savings calculator, Zap inventory, hardened server and human approval."
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}"><link rel="canonical" href="{BASE}{path}"><link rel="alternate" hreflang="{"en" if es else "es"}" href="{BASE}{alt}"><link rel="alternate" hreflang="{lang}" href="{BASE}{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preload" href="/fonts/SpaceGrotesk-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css"><script src="/theme.js" defer></script><script src="/calc.js" defer></script></head>
<body><a class="skip" href="#main">{t("Skip to content", "Saltar al contenido")}</a>
<div class="wrap"><header class="top"><a class="brand" href="{path}"><span class="pipe" aria-hidden="true"><i></i><i></i><i></i></span>{t("Zapier to n8n", "De Zapier a n8n")}</a>
<nav aria-label="{t("Main", "Principal")}"><a class="chip" href="#calculadora">{t("Calculator", "Calculadora")}</a><a class="chip" href="{alt}" lang="{"en" if es else "es"}">{t("Español", "English")}</a><button class="theme-btn" id="theme" type="button">{t("Dark / light", "Oscuro / claro")}</button></nav></header></div>
<main id="main" class="wrap">{body}</main>
<footer class="wrap"><p>{t("Ferretería Los Alcarrizos is a fictional client.", "Ferretería Los Alcarrizos es un cliente ficticio.")} Jeremy López · Jeiperd Solutions</p></footer></body></html>"""


FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#141414"/><circle cx="8" cy="16" r="3.4" fill="#ff7ac0"/><circle cx="16" cy="16" r="3.4" fill="#f1efe9"/><circle cx="24" cy="16" r="3.4" fill="#f1efe9"/></svg>'


def main():
    if SITE.exists():
        for c in SITE.iterdir():
            if c.name != ".vercel":
                shutil.rmtree(c) if c.is_dir() else c.unlink()
    SITE.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    for f in ("site.css", "calc.js"):
        shutil.copy(ROOT / "web" / f, SITE / f)
    shutil.copy(ROOT.parent / "pp11-vigia-externo" / "web" / "theme.js", SITE / "theme.js")
    (SITE / "es").mkdir()
    (SITE / "index.html").write_text(page("en"), encoding="utf-8")
    (SITE / "es" / "index.html").write_text(page("es"), encoding="utf-8")
    (SITE / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>{BASE}/</loc></url>\n  <url><loc>{BASE}/es/</loc></url>\n</urlset>\n', encoding="utf-8")
    shutil.copy(ROOT / "vercel.json", SITE / "vercel.json")
    print("ok: sitio en", SITE)


if __name__ == "__main__":
    main()
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
