"""Genera los flujos de n8n a partir de la especificación de cada Zap.
- workflows/lab/*.json: se ejecutan en el laboratorio (Webhook → Code "Prepare" → HTTP al servicio simulado).
  Los que envían a terceros pasan por: aviso de aprobación con enlace → Wait (reanuda por webhook) → Code que exige ?approved=true.
- workflows/prod/*.json: plantillas con los nodos reales de cada aplicación (credenciales por configurar en cada cliente).
- Z00: flujo de alertas (Error Trigger) que reciben todos los demás como errorWorkflow."""
from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOCK = "http://mock:8000"
P = "$('Prepare').first().json"
ERROR_ID = "pp19labZ00errors"

# Código de "Prepare" por Zap: recibe el cuerpo del webhook; devuelve [] para detener el flujo.
SPEC = {
    "Z01": {"prep": "const b = $input.first().json.body || {};\nreturn [{ json: { email: String(b.email || '').trim().toLowerCase(), name: String(b.name || '').trim().split(/\\s+/).map(w => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase()).join(' ') } }];",
            "sends": [("hubspot", "{ email: P.email, firstname: P.name }")]},
    "Z02": {"prep": "const b = $input.first().json.body || {};\nreturn [{ json: { order_id: b.order_id, total: Number(b.total) } }];",
            "sends": [("sheets", "{ sheet: 'ventas', row: [P.order_id, P.total] }")]},
    "Z03": {"prep": "const b = $input.first().json.body || {};\nreturn [{ json: { invoice: b.invoice, amount: String(b.amount) } }];",
            "sends": [("slack", "{ channel: '#ventas', text: 'Pago recibido: ' + P.invoice + ' por $' + P.amount }")]},
    "Z04": {"prep": "const b = $input.first().json.body || {};\nconst name = String(b.name || '').split(' ')[0];\nreturn [{ json: { to: b.email, subject: 'Bienvenido a Ferretería Los Alcarrizos', text: 'Hola ' + name + ', gracias por su primera compra.' } }];",
            "approval": True, "sends": [("gmail", "{ to: P.to, subject: P.subject, body: P.text }")]},
    "Z05": {"prep": "const items = ($input.first().json.body || {}).items || [];\nconst low = items.filter(i => Number(i.stock) < Number(i.min));\nif (!low.length) return [];\nreturn [{ json: { low } }];",
            "sends": [("slack", "{ channel: '#inventario', text: 'Inventario bajo: ' + P.low.map(i => i.sku + ' (' + i.stock + ')').join(', ') }")]},
    "Z06": {"prep": "const s = ($input.first().json.body || {}).sales || [];\nconst total = s.reduce((a, x) => a + Number(x.total || 0), 0);\nreturn [{ json: { count: s.length, total: Math.round(total * 100) / 100 } }];",
            "sends": [("gmail-interno", "{ to: 'dueno@ferreteria-demo.test', subject: 'Ventas del día', body: P.count + ' ventas, total $' + P.total }")]},
    "Z07": {"prep": "const b = $input.first().json.body || {};\nif (Number(b.stock) >= Number(b.min)) return [];\nreturn [{ json: { to: b.supplier_email, subject: 'Orden de compra ' + b.sku, text: 'Por favor envíen ' + (Number(b.min) * 2 - Number(b.stock)) + ' unidades de ' + b.sku + '.' } }];",
            "approval": True, "sends": [("gmail", "{ to: P.to, subject: P.subject, body: P.text }")]},
    "Z08": {"prep": "const b = $input.first().json.body || {};\nreturn [{ json: { phone: b.phone, text: 'Ferretería Los Alcarrizos: su entrega está agendada para ' + b.date + '.' } }];",
            "approval": True, "sends": [("twilio", "{ to: P.phone, body: P.text }")]},
    "Z09": {"prep": "const b = $input.first().json.body || {};\nreturn [{ json: { rating: Number(b.rating), text: String(b.text || '') } }];",
            "sends": [("slack", "{ channel: '#resenas', text: 'Reseña nueva (' + P.rating + ' estrellas): ' + P.text }")]},
    "Z10": {"prep": "const b = $input.first().json.body || {};\nreturn [{ json: { refund_id: b.refund_id, amount: Number(b.amount) } }];",
            "sends": [("sheets", "{ sheet: 'reembolsos', row: [P.refund_id, P.amount] }"), ("slack", "{ channel: '#ventas', text: 'Reembolso ' + P.refund_id + ': $' + P.amount }")]},
    "Z11": {"prep": "const b = $input.first().json.body || {};\nreturn [{ json: { filename: b.filename, supplier: b.supplier } }];",
            "sends": [("drive", "{ folder: 'Facturas proveedores', file: P.filename }"), ("sheets", "{ sheet: 'facturas', row: [P.supplier, P.filename] }")]},
    "Z12": {"prep": "return [{ json: { file: 'respaldo-' + new Date().toISOString().slice(0, 10) + '.csv' } }];",
            "sends": [("drive", "{ folder: 'Respaldos', file: P.file }")]},
}

PROD_TRIGGER = {"Typeform": "n8n-nodes-base.typeformTrigger", "Shopify": "n8n-nodes-base.shopifyTrigger", "QuickBooks Online": "n8n-nodes-base.webhook",
                "Schedule": "n8n-nodes-base.scheduleTrigger", "Google Sheets": "n8n-nodes-base.googleSheetsTrigger",
                "Google Calendar": "n8n-nodes-base.googleCalendarTrigger", "Google Business Profile": "n8n-nodes-base.scheduleTrigger", "Gmail": "n8n-nodes-base.gmailTrigger"}
PROD_ACTION = {"hubspot": "n8n-nodes-base.hubspot", "sheets": "n8n-nodes-base.googleSheets", "slack": "n8n-nodes-base.slack", "gmail": "n8n-nodes-base.gmail",
               "gmail-interno": "n8n-nodes-base.gmail", "twilio": "n8n-nodes-base.twilio", "drive": "n8n-nodes-base.googleDrive"}


def _id() -> str:
    return str(uuid.uuid4())


def _expr(obj: str) -> str:
    return "={{ JSON.stringify(" + obj.replace("P.", P + ".") + ") }}"


def _http(name, service, body_obj, x):
    return {"parameters": {"method": "POST", "url": f"{MOCK}/{service}", "sendBody": True, "specifyBody": "json", "jsonBody": _expr(body_obj), "options": {}},
            "id": _id(), "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [x, 0]}


def _chain(nodes):
    conns = {}
    for a, b in zip(nodes, nodes[1:]):
        conns[a["name"]] = {"main": [[{"node": b["name"], "type": "main", "index": 0}]]}
    return conns


def lab_workflow(zid: str, title: str) -> dict:
    s = SPEC[zid]
    nodes = [{"parameters": {"httpMethod": "POST", "path": zid.lower(), "responseMode": "onReceived", "options": {}}, "id": _id(), "name": "Webhook",
              "type": "n8n-nodes-base.webhook", "typeVersion": 2, "position": [0, 0], "webhookId": _id()},
             {"parameters": {"jsCode": s["prep"]}, "id": _id(), "name": "Prepare", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [220, 0]}]
    x = 440
    if s.get("approval"):
        nodes.append({"parameters": {"method": "POST", "url": f"{MOCK}/approval", "sendBody": True, "specifyBody": "json",
                                     "jsonBody": "={{ JSON.stringify({ zap: '" + zid + "', preview: " + P + ", resumeUrl: $execution.resumeUrl }) }}", "options": {}},
                      "id": _id(), "name": "Pedir aprobación", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [x, 0]})
        nodes.append({"parameters": {"resume": "webhook", "options": {}}, "id": _id(), "name": "Esperar aprobación", "type": "n8n-nodes-base.wait",
                      "typeVersion": 1.1, "position": [x + 220, 0], "webhookId": _id()})
        nodes.append({"parameters": {"jsCode": "const q = $input.first().json.query || {};\nif (q.approved !== 'true') return [];\nreturn [{ json: " + P + " }];"},
                      "id": _id(), "name": "Solo si aprobado", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [x + 440, 0]})
        x += 660
    for i, (service, body) in enumerate(s["sends"]):
        nodes.append(_http(f"Enviar a {service}", service, body, x + 220 * i))
    return {"id": f"pp19lab{zid}{'0' * (9 - len(zid))}"[:16], "name": f"{zid} · {title} (lab)", "nodes": nodes, "connections": _chain(nodes),
            "active": False, "settings": {"executionOrder": "v1", "errorWorkflow": ERROR_ID}, "pinData": {}}


def error_workflow() -> dict:
    nodes = [{"parameters": {}, "id": _id(), "name": "Error Trigger", "type": "n8n-nodes-base.errorTrigger", "typeVersion": 1, "position": [0, 0]},
             {"parameters": {"method": "POST", "url": f"{MOCK}/alerts", "sendBody": True, "specifyBody": "json",
                             "jsonBody": "={{ JSON.stringify({ workflow: $json.workflow.name, error: ($json.execution.error || {}).message || 'error' }) }}", "options": {}},
              "id": _id(), "name": "Alertar", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [220, 0]}]
    return {"id": ERROR_ID, "name": "Z00 · Alertas de error (lab)", "nodes": nodes, "connections": _chain(nodes), "active": False,
            "settings": {"executionOrder": "v1"}, "pinData": {}}


def prod_workflow(z: dict) -> dict:
    zid, s = z["id"], SPEC[z["id"]]
    trig = PROD_TRIGGER[z["trigger"]["app"]]
    nodes = [{"parameters": {}, "id": _id(), "name": f'{z["trigger"]["app"]}: {z["trigger"]["event"]}', "type": trig, "typeVersion": 1, "position": [0, 0],
              "notes": "Configurar credenciales del cliente en n8n (nunca en el repositorio)."},
             {"parameters": {"jsCode": s["prep"].replace("$input.first().json.body", "$input.first().json")}, "id": _id(), "name": "Prepare", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [220, 0]}]
    x = 440
    if s.get("approval"):
        nodes += [{"parameters": {}, "id": _id(), "name": "Pedir aprobación (Slack/Telegram con enlace)", "type": "n8n-nodes-base.slack", "typeVersion": 2.2, "position": [x, 0],
                   "notes": "Mensaje al responsable con vista previa y el enlace {{$execution.resumeUrl}}?approved=true"},
                  {"parameters": {"resume": "webhook", "options": {}}, "id": _id(), "name": "Esperar aprobación", "type": "n8n-nodes-base.wait", "typeVersion": 1.1, "position": [x + 220, 0], "webhookId": _id()},
                  {"parameters": {"jsCode": "const q = $input.first().json.query || {};\nif (q.approved !== 'true') return [];\nreturn [{ json: " + P + " }];"},
                   "id": _id(), "name": "Solo si aprobado", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [x + 440, 0]}]
        x += 660
    for i, (service, _body) in enumerate(s["sends"]):
        nodes.append({"parameters": {}, "id": _id(), "name": f"{service}", "type": PROD_ACTION[service], "typeVersion": 1, "position": [x + 220 * i, 0],
                      "notes": "Plantilla: completar recurso y operación al instalar para el cliente."})
    return {"name": f"{zid} · {z['title']}", "nodes": nodes, "connections": _chain(nodes), "active": False,
            "settings": {"executionOrder": "v1", "errorWorkflow": "(id del flujo de alertas del cliente)"}, "pinData": {}}


def main():
    inv = json.loads((ROOT / "lab" / "zaps.json").read_text(encoding="utf-8"))
    lab, prod = ROOT / "workflows" / "lab", ROOT / "workflows" / "prod"
    for d in (lab, prod):
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.json"):
            f.unlink()
    (lab / "Z00.json").write_text(json.dumps(error_workflow(), ensure_ascii=False, indent=1), encoding="utf-8")
    for z in inv["zaps"]:
        (lab / f"{z['id']}.json").write_text(json.dumps(lab_workflow(z["id"], z["title"]), ensure_ascii=False, indent=1), encoding="utf-8")
        (prod / f"{z['id']}.json").write_text(json.dumps(prod_workflow(z), ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok:", len(list(lab.glob("*.json"))), "flujos lab,", len(list(prod.glob("*.json"))), "plantillas prod")


if __name__ == "__main__":
    main()
