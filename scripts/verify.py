"""Verificación de P19 → verificacion/resultados.json
- flujos (scripts/test_flows.py: nivel 1 siempre, nivel 2 con Docker)
- scripts del servidor: bash -n y simulación en WSL (no modifica nada)
- sitio: axe en claro/oscuro y calculadora con 4 facturas en un navegador real
Uso: python scripts/verify.py   (añadir --sin-docker para saltar n8n real)"""
import functools
import json
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
SCRIPTS = ROOT / "infra" / "scripts"


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def wsl(*args):
    r = subprocess.run(["wsl", "-d", "Ubuntu", "--", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=SCRIPTS)
    return r.returncode, (r.stdout + r.stderr)


def scripts_check():
    out = {}
    for f in ("harden.sh", "backup.sh", "restore-test.sh", "audit.sh"):
        out[f"syntax:{f}"] = wsl("bash", "-n", f)[0] == 0
    rc, txt = wsl("bash", "harden.sh", "--user", "deploy", "--pubkey", "ssh-ed25519 AAAATEST demo", "--dry-run")
    out["harden_dry_run"] = rc == 0 and "PasswordAuthentication no" in txt and "ufw --force enable" in txt and "fail2ban" in txt
    out["harden_rejects_bad_key"] = wsl("bash", "harden.sh", "--user", "deploy", "--pubkey", "nope", "--dry-run")[0] != 0
    rc, txt = wsl("env", "BACKUP_AGE_RECIPIENT=age1demo", "BACKUP_RCLONE_REMOTE=r:demo", "bash", "backup.sh", "--dry-run")
    out["backup_dry_run_encrypts"] = rc == 0 and "age -r" in txt and "rclone copy" in txt
    rc, txt = wsl("env", "BACKUP_RCLONE_REMOTE=r:demo", "bash", "restore-test.sh", "--key", "/tmp/k", "--dry-run")
    out["restore_dry_run"] = rc == 0 and "pg_restore" in txt
    return out


def site_check():
    from axe_playwright_python.sync_playwright import Axe
    from playwright.sync_api import sync_playwright
    srv = ThreadingHTTPServer(("127.0.0.1", 4350), functools.partial(Q, directory=str(ROOT / "site")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    tags = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
    axe, calc = {}, {}
    cases = {"factura_40_mant_49": (40, 49, "bad"), "factura_103_sin_mant": (103.5, 0, "good"), "factura_103_mant_49": (103.5, 49, "warn"), "factura_400_mant_99": (400, 99, "good")}
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            for path in ("/", "/es/"):
                for scheme in ("light", "dark"):
                    p = b.new_page(color_scheme=scheme)
                    p.goto(f"http://127.0.0.1:4350{path}", wait_until="networkidle")
                    v = Axe().run(p, options={"runOnly": {"type": "tag", "values": tags}}).response["violations"]
                    axe[f"{path} {scheme}"] = [(x["id"], len(x["nodes"])) for x in v]
                    p.close()
            p = b.new_page()
            p.goto("http://127.0.0.1:4350/es/", wait_until="networkidle")
            for name, (bill, care, want) in cases.items():
                p.fill("#zapier", str(bill))
                p.select_option("#care", str(care))
                p.fill("#migration", "800")
                p.dispatch_event("#calc", "input")
                got = p.get_attribute("#verdict", "class").split()[-1]
                calc[name] = {"expected": want, "got": got, "text": p.inner_text("#v-tag")}
            b.close()
    finally:
        srv.shutdown()
    return axe, calc


def main():
    args = [PY, str(ROOT / "scripts" / "test_flows.py")] + (["--sin-docker"] if "--sin-docker" in sys.argv else [])
    subprocess.run(args, cwd=ROOT)
    flows = json.loads((ROOT / "verificacion" / "flujos.json").read_text(encoding="utf-8"))
    sc = scripts_check()
    subprocess.run([PY, str(ROOT / "scripts" / "build_site.py")], cwd=ROOT, capture_output=True)
    axe, calc = site_check()
    l2 = flows["level2"]
    l2_txt = None if "skipped" in l2 else f'{l2["passed"]}/{l2["total"]}'
    res = {"flows": flows, "server_scripts": sc, "axe": axe, "calculator": calc,
           "summary": {"flows_logic": f'{flows["level1"]["passed"]}/{flows["level1"]["total"]}', "n8n_real": l2_txt,
                       "n8n_extra": None if "skipped" in l2 else {"rejection_blocks_send": l2["rejection_blocks_send"], "error_alert": l2["error_alert"], "stop_when_nothing_to_do": l2["stop_when_nothing_to_do"], "version": l2["n8n_version"]},
                       "scripts": f"{sum(sc.values())}/{len(sc)}", "axe": sum(n for v in axe.values() for _, n in v),
                       "calculator": f"{sum(c['expected'] == c['got'] for c in calc.values())}/{len(calc)}"}}
    (ROOT / "verificacion" / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    subprocess.run([PY, str(ROOT / "scripts" / "build_site.py")], cwd=ROOT, capture_output=True)
    print(json.dumps(res["summary"], ensure_ascii=False, indent=1))
    if any(axe.values()):
        print("axe:", {k: v for k, v in axe.items() if v})
    for k, v in calc.items():
        if v["expected"] != v["got"]:
            print("calc:", k, v)
    for k, v in sc.items():
        if not v:
            print("script:", k)


if __name__ == "__main__":
    main()
