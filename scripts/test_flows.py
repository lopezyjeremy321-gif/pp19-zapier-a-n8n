"""Pruebas de los 13 flujos de laboratorio.
Nivel 1 (siempre): estructura de cada flujo + ejecución con Node del código "Prepare" con datos de ejemplo.
Nivel 2 (si Docker responde): n8n real (compose.lab.yml), importación por CLI, prueba por webhook de los 12 flujos,
aprobación y rechazo por resumeUrl, y alerta del flujo de errores.
Salida: verificacion/flujos.json"""
import json
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "workflows" / "lab"
COMPOSE = ["docker", "compose", "-f", str(ROOT / "infra" / "compose.lab.yml")]
N8N, MOCK = "http://localhost:5678", "http://localhost:8000"

# (payload, comprobación sobre la salida de Prepare) — None = Prepare debe detener el flujo
CASES = {
    "Z01": ({"email": "  Ana@Example.COM ", "name": "ana pérez"}, {"email": "ana@example.com", "name": "Ana Pérez"}),
    "Z02": ({"order_id": "1043", "total": "59.90"}, {"order_id": "1043", "total": 59.9}),
    "Z03": ({"invoice": "F-221", "amount": 120}, {"invoice": "F-221", "amount": "120"}),
    "Z04": ({"email": "ana@example.com", "name": "Ana Pérez"}, {"to": "ana@example.com", "subject": "Bienvenido a Ferretería Los Alcarrizos"}),
    "Z05": ({"items": [{"sku": "TOR-8", "stock": 3, "min": 10}, {"sku": "MAR-1", "stock": 20, "min": 5}]}, {"low": [{"sku": "TOR-8", "stock": 3, "min": 10}]}),
    "Z06": ({"sales": [{"total": 10.5}, {"total": 20.25}]}, {"count": 2, "total": 30.75}),
    "Z07": ({"sku": "TOR-8", "stock": 3, "min": 10, "supplier_email": "ventas@proveedor-demo.test"}, {"to": "ventas@proveedor-demo.test", "subject": "Orden de compra TOR-8"}),
    "Z08": ({"phone": "+18095550199", "date": "viernes 10:00"}, {"phone": "+18095550199"}),
    "Z09": ({"rating": 5, "text": "Muy buena atención"}, {"rating": 5, "text": "Muy buena atención"}),
    "Z10": ({"refund_id": "R-9", "amount": "15"}, {"refund_id": "R-9", "amount": 15}),
    "Z11": ({"filename": "factura-778.pdf", "supplier": "Cemento Cibao"}, {"filename": "factura-778.pdf", "supplier": "Cemento Cibao"}),
    "Z12": ({}, None),
}
STOP_CASES = {"Z05": {"items": [{"sku": "MAR-1", "stock": 20, "min": 5}]}, "Z07": {"sku": "TOR-8", "stock": 12, "min": 10, "supplier_email": "x@y.test"}}
APPROVAL = {"Z04": "gmail", "Z07": "gmail", "Z08": "twilio"}
EXPECT_SERVICES = {"Z01": ["hubspot"], "Z02": ["sheets"], "Z03": ["slack"], "Z04": ["approval"], "Z05": ["slack"], "Z06": ["gmail-interno"], "Z07": ["approval"],
                   "Z08": ["approval"], "Z09": ["slack"], "Z10": ["sheets", "slack"], "Z11": ["drive", "sheets"], "Z12": ["drive"]}


def run_prepare(code: str, body: dict):
    js = ("const $input = { first: () => ({ json: { body: " + json.dumps(body) + " } }) };\n"
          "const out = (function () {\n" + code + "\n})();\nconsole.log(JSON.stringify(out));")
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:200])
    return json.loads(r.stdout)


def level1():
    rows = []
    for f in sorted(LAB.glob("Z*.json")):
        w = json.loads(f.read_text(encoding="utf-8"))
        zid = f.stem
        names = [n["name"] for n in w["nodes"]]
        problems = []
        if any(n.get("credentials") for n in w["nodes"]):
            problems.append("tiene credenciales")
        linked = set(w["connections"]) | {c["node"] for v in w["connections"].values() for c in v["main"][0]}
        if set(names) != linked:
            problems.append("nodos sin conectar")
        for n in w["nodes"]:
            if n["type"].endswith("httpRequest") and not n["parameters"]["url"].startswith("http://mock:8000/"):
                problems.append("HTTP fuera del simulador")
        if zid != "Z00":
            if w["settings"].get("errorWorkflow") != "pp19labZ00errors":
                problems.append("sin flujo de errores")
            if zid in APPROVAL:
                i_wait, i_check = names.index("Esperar aprobación"), names.index("Solo si aprobado")
                first_send = min(i for i, n in enumerate(names) if n.startswith("Enviar a"))
                if not (i_wait < i_check < first_send):
                    problems.append("el envío no está detrás de la aprobación")
            prep = next(n for n in w["nodes"] if n["name"] == "Prepare")["parameters"]["jsCode"]
            body, expect = CASES[zid]
            out = run_prepare(prep, body)
            if expect is None:
                ok = bool(out) and "file" in out[0]["json"]
            else:
                ok = bool(out) and all(out[0]["json"].get(k) == v for k, v in expect.items())
            if not ok:
                problems.append(f"Prepare devolvió {out}")
            if zid in STOP_CASES and run_prepare(prep, STOP_CASES[zid]) != []:
                problems.append("Prepare no detiene el flujo cuando no corresponde enviar")
        rows.append({"flow": zid, "ok": not problems, "problems": problems})
    return rows


def docker_ok():
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=30).returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def records():
    for _ in range(3):
        try:
            return httpx.get(f"{MOCK}/_records", timeout=30).json()
        except httpx.HTTPError:
            time.sleep(2)
    return []


def post(path, payload):
    """POST al webhook con reintentos; devuelve el código HTTP o 0 si no respondió."""
    for _ in range(3):
        try:
            return httpx.post(f"{N8N}/webhook/{path}", json=payload, timeout=30).status_code
        except httpx.HTTPError:
            time.sleep(3)
    return 0


def resume(url, approved):
    """POST a la URL firmada SIN modificarla; la decisión va en el cuerpo."""
    for _ in range(3):
        try:
            return httpx.post(url, json={"approved": approved == "true"}, timeout=30).status_code
        except httpx.HTTPError:
            time.sleep(3)
    return 0


def wait_published(n, timeout=120):
    """Espera a que n8n anuncie los flujos publicados tras el reinicio."""
    end = time.time() + timeout
    while time.time() < end:
        logs = subprocess.run(COMPOSE + ["logs", "--tail", "40", "n8n"], capture_output=True, text=True).stdout
        if f"{n} published workflows" in logs.split("Version:")[-1]:
            return True
        time.sleep(3)
    return False


def wait_for(pred, timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        r = records()
        if pred(r):
            return r
        time.sleep(0.5)
    return records()


def level2():
    subprocess.run(COMPOSE + ["up", "-d"], check=True, capture_output=True)
    for _ in range(90):
        try:
            if httpx.get(f"{N8N}/healthz", timeout=3).status_code == 200:
                break
        except httpx.HTTPError:
            pass
        time.sleep(2)
    version = subprocess.run(COMPOSE + ["exec", "-T", "n8n", "n8n", "--version"], capture_output=True, text=True).stdout.strip()
    # La importación falla si n8n aún está migrando su base de datos: reintentar.
    imp = None
    for _ in range(10):
        imp = subprocess.run(COMPOSE + ["exec", "-T", "n8n", "n8n", "import:workflow", "--separate", "--input=/workflows"], capture_output=True, text=True)
        if "Successfully imported" in imp.stdout + imp.stderr:
            break
        time.sleep(6)
    ids = [json.loads(f.read_text(encoding="utf-8"))["id"] for f in sorted(LAB.glob("Z*.json"))]
    # n8n 3.x: publish:workflow por flujo (update:workflow ya no existe)
    act = None
    for i in ids:
        act = subprocess.run(COMPOSE + ["exec", "-T", "n8n", "n8n", "publish:workflow", f"--id={i}"], capture_output=True, text=True)
    subprocess.run(COMPOSE + ["restart", "n8n"], capture_output=True)
    for _ in range(60):
        try:
            if httpx.get(f"{N8N}/healthz", timeout=3).status_code == 200:
                break
        except httpx.HTTPError:
            pass
        time.sleep(2)
    published = wait_published(len(ids))
    time.sleep(3)
    results = {}
    for zid, (payload, _) in CASES.items():
        httpx.delete(f"{MOCK}/_records", timeout=30)
        code = post(zid.lower(), payload)
        want = EXPECT_SERVICES[zid]
        recs = wait_for(lambda rr: all(any(x["service"] == s for x in rr) for s in want))
        got = [x["service"] for x in recs]
        res = {"webhook": code, "services": got, "ok": code == 200 and all(s in got for s in want)}
        if zid in APPROVAL:
            sent_before = any(x["service"] == APPROVAL[zid] for x in recs)
            appr = next((x for x in recs if x["service"] == "approval"), None)
            approved_sent = False
            if appr:
                url = appr["body"]["resumeUrl"]
                resume(url, "true")
                recs2 = wait_for(lambda rr: any(x["service"] == APPROVAL[zid] for x in rr))
                approved_sent = any(x["service"] == APPROVAL[zid] for x in recs2)
            res.update(sent_before_approval=sent_before, sent_after_approval=approved_sent, ok=res["ok"] and not sent_before and approved_sent)
        results[zid] = res
    # rechazo: Z08 con approved=false no envía SMS
    httpx.delete(f"{MOCK}/_records", timeout=30)
    post("z08", CASES["Z08"][0])
    recs = wait_for(lambda rr: any(x["service"] == "approval" for x in rr))
    appr = next((x for x in recs if x["service"] == "approval"), None)
    if appr:
        resume(appr["body"]["resumeUrl"], "false")
    time.sleep(4)
    rejected_ok = bool(appr) and not any(x["service"] == "twilio" for x in records())
    # error: Z03 con FAIL → alerta
    httpx.delete(f"{MOCK}/_records", timeout=30)
    post("z03", {"invoice": "F-1", "amount": "FAIL"})
    recs = wait_for(lambda rr: any(x["service"] == "alerts" for x in rr), timeout=30)
    alert_ok = any(x["service"] == "alerts" for x in recs)
    # parada: Z05 sin inventario bajo no avisa
    httpx.delete(f"{MOCK}/_records", timeout=30)
    post("z05", STOP_CASES["Z05"])
    time.sleep(4)
    stop_ok = not any(x["service"] == "slack" for x in records())
    logs = subprocess.run(COMPOSE + ["logs", "--tail", "30", "n8n"], capture_output=True, text=True).stdout[-1500:]
    return {"published_after_restart": published, "n8n_version": version, "import_rc": imp.returncode, "activate_rc": act.returncode if act else None, "flows": results,
            "rejection_blocks_send": rejected_ok, "error_alert": alert_ok, "stop_when_nothing_to_do": stop_ok,
            "passed": sum(v["ok"] for v in results.values()), "total": len(results), "log_tail": logs if sum(v["ok"] for v in results.values()) < len(results) else ""}


def main():
    l1 = level1()
    out = {"level1": {"passed": sum(r["ok"] for r in l1), "total": len(l1), "detail": l1}}
    if "--sin-docker" not in sys.argv and docker_ok():
        try:
            out["level2"] = level2()
        finally:
            if "--dejar-arriba" not in sys.argv:
                subprocess.run(COMPOSE + ["down", "-v"], capture_output=True)
    else:
        out["level2"] = {"skipped": "Docker no responde en esta máquina; solo se ejecutó el nivel 1."}
    (ROOT / "verificacion").mkdir(exist_ok=True)
    (ROOT / "verificacion" / "flujos.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"level1": {k: out["level1"][k] for k in ("passed", "total")},
                      "level2": {k: v for k, v in out["level2"].items() if k not in ("flows", "log_tail")}}, ensure_ascii=False, indent=1))
    for r in l1:
        if not r["ok"]:
            print("  ", r)
    if "flows" in out["level2"]:
        for k, v in out["level2"]["flows"].items():
            if not v["ok"]:
                print("  ", k, v)


if __name__ == "__main__":
    main()
