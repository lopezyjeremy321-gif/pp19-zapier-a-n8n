"""Inventario de Zaps → plan de migración a n8n.
- Tareas de Zapier al mes = ejecuciones × pasos de acción (los disparadores y los filtros no cuentan como tarea).
- Cada paso se mapea a su nodo de n8n; se marca si es directo, vía HTTP/Webhook o sin equivalente.
- Los Zaps que envían a terceros (clientes, proveedores) se migran con cola de aprobación humana."""
from __future__ import annotations

# (app, evento/acción) -> (nodo n8n, tipo de equivalencia, nota)
TRIGGERS = {
    "Typeform": ("Typeform Trigger", "directo", ""),
    "Shopify": ("Shopify Trigger", "directo", ""),
    "QuickBooks Online": ("Webhook (QuickBooks webhooks)", "via_http", "n8n no tiene disparador de QuickBooks: se usa el webhook de QuickBooks"),
    "Schedule": ("Schedule Trigger", "directo", ""),
    "Google Sheets": ("Google Sheets Trigger", "directo", ""),
    "Google Calendar": ("Google Calendar Trigger", "directo", ""),
    "Google Business Profile": ("Schedule + HTTP Request (API de Business Profile)", "sin_equivalente", "No hay nodo oficial: consulta programada a la API y comparación con la última reseña vista"),
    "Gmail": ("Gmail Trigger", "directo", ""),
}
ACTIONS = {
    "Formatter": ("Set / Code", "directo", "Las transformaciones se hacen con Set o Code"),
    "Filter": ("IF", "directo", ""),
    "HubSpot": ("HubSpot", "directo", ""),
    "Google Sheets": ("Google Sheets", "directo", ""),
    "Slack": ("Slack", "directo", ""),
    "Gmail": ("Gmail", "directo", ""),
    "Twilio": ("Twilio", "directo", ""),
    "Google Drive": ("Google Drive", "directo", ""),
}
NON_TASK = {"Filter"}  # en Zapier los filtros no consumen tareas


def plan(inv: dict) -> dict:
    rows, total_tasks = [], 0
    for z in inv["zaps"]:
        tasks_per_run = sum(1 for s in z["steps"] if s["app"] not in NON_TASK)
        tasks = tasks_per_run * z["runs_per_month"]
        total_tasks += tasks
        trig = TRIGGERS[z["trigger"]["app"]]
        nodes = [{"from": f'{z["trigger"]["app"]}: {z["trigger"]["event"]}', "to": trig[0], "kind": trig[1], "note": trig[2]}]
        for s in z["steps"]:
            a = ACTIONS[s["app"]]
            nodes.append({"from": f'{s["app"]}: {s["action"]}', "to": a[0], "kind": a[1], "note": a[2]})
        approval = bool(z.get("sends_to_third_party"))
        if approval:
            nodes.insert(-1, {"from": "(nuevo)", "to": "Wait (aprobación humana por enlace)", "kind": "mejora", "note": "Nada sale a terceros sin que una persona apruebe"})
        worst = "sin_equivalente" if any(n["kind"] == "sin_equivalente" for n in nodes) else "via_http" if any(n["kind"] == "via_http" for n in nodes) else "directo"
        rows.append({"id": z["id"], "title": z["title"], "runs_per_month": z["runs_per_month"], "tasks_per_month": tasks,
                     "needs_approval": approval, "equivalence": worst, "nodes": nodes})
    return {"client": inv["client"], "zaps": rows, "total_tasks_per_month": total_tasks,
            "by_equivalence": {k: sum(r["equivalence"] == k for r in rows) for k in ("directo", "via_http", "sin_equivalente")},
            "with_approval": sum(r["needs_approval"] for r in rows)}


def savings(zapier_monthly: float, vps_monthly: float, care_monthly: float, migration_once: float, months: int = 12) -> dict:
    """Ahorro con supuestos explícitos. No se inventan precios de Zapier: se usa la factura del cliente."""
    before = zapier_monthly * months
    after = (vps_monthly + care_monthly) * months + migration_once
    monthly_saving = zapier_monthly - vps_monthly - care_monthly
    payback = (migration_once / monthly_saving) if monthly_saving > 0 else None
    return {"months": months, "zapier_total": round(before, 2), "n8n_total": round(after, 2), "saving_total": round(before - after, 2),
            "monthly_saving_after_migration": round(monthly_saving, 2), "payback_months": round(payback, 1) if payback else None}
