"""Inventario, ahorro, generador de flujos y contraste de tokens."""
import json
import re
import unittest
from pathlib import Path

from migra.inventory import plan, savings
from migra.n8n_gen import SPEC, error_workflow, lab_workflow, prod_workflow

ROOT = Path(__file__).resolve().parent.parent
INV = json.loads((ROOT / "lab" / "zaps.json").read_text(encoding="utf-8"))


class Inventory(unittest.TestCase):
    def test_totales(self):
        p = plan(INV)
        self.assertEqual(len(p["zaps"]), 12)
        self.assertEqual(p["total_tasks_per_month"], 1968)
        self.assertEqual(p["by_equivalence"], {"directo": 10, "via_http": 1, "sin_equivalente": 1})
        self.assertEqual(p["with_approval"], 3)

    def test_filtros_no_cuentan_como_tarea(self):
        z = next(x for x in plan(INV)["zaps"] if x["id"] == "Z05")
        self.assertEqual(z["tasks_per_month"], 2 * 30)

    def test_aprobacion_antes_del_envio(self):
        z = next(x for x in plan(INV)["zaps"] if x["id"] == "Z04")
        names = [n["to"] for n in z["nodes"]]
        self.assertLess(names.index("Wait (aprobación humana por enlace)"), names.index("Gmail"))


class Savings(unittest.TestCase):
    def test_conviene(self):
        s = savings(400, 12, 99, 1500)
        self.assertGreater(s["saving_total"], 0)
        self.assertEqual(s["payback_months"], 5.2)

    def test_no_conviene_con_factura_baja_y_mantenimiento(self):
        s = savings(103.5, 8, 49, 800)
        self.assertLess(s["saving_total"], 0)

    def test_sin_ahorro_mensual_no_hay_recuperacion(self):
        self.assertIsNone(savings(40, 8, 49, 800)["payback_months"])


class Generator(unittest.TestCase):
    def test_flujos_lab(self):
        ids = set()
        for z in INV["zaps"]:
            w = lab_workflow(z["id"], z["title"])
            ids.add(w["id"])
            self.assertEqual(len(w["id"]), 16)
            self.assertEqual(w["settings"]["errorWorkflow"], error_workflow()["id"])
            names = [n["name"] for n in w["nodes"]]
            if SPEC[z["id"]].get("approval"):
                self.assertTrue(names.index("Esperar aprobación") < names.index("Solo si aprobado") < len(names) - 1)
            for n in w["nodes"]:
                self.assertNotIn("credentials", n)
        self.assertEqual(len(ids), 12)

    def test_plantillas_prod_usan_nodos_reales(self):
        w = prod_workflow(INV["zaps"][0])
        types = [n["type"] for n in w["nodes"]]
        self.assertIn("n8n-nodes-base.typeformTrigger", types)
        self.assertIn("n8n-nodes-base.hubspot", types)


CSS = (ROOT / "web" / "site.css").read_text(encoding="utf-8")
END = CSS.index("Capa 2")
PRIMS = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})", CSS[:END]))


def block(rx):
    return dict(re.findall(r"--([\w-]+):\s*var\(--([\w-]+)\)", re.search(rx + r"\s*\{([^}]*)\}", CSS).group(1)))


def ratio(a, b):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


class Tokens(unittest.TestCase):
    def test_contraste(self):
        text = [("fg", "bg"), ("fg", "surface"), ("fg", "surface-2"), ("fg-muted", "bg"), ("fg-muted", "surface"), ("fg-muted", "surface-2"),
                ("accent", "bg"), ("accent", "accent-bg"), ("good", "good-bg"), ("bad", "bad-bg"), ("warn", "warn-bg"), ("fg", "good-bg"),
                ("fg", "bad-bg"), ("fg", "warn-bg"), ("action-fg", "action-bg")]
        ui = [("border-strong", "surface"), ("focus", "bg"), ("good", "surface"), ("bad", "surface"), ("warn", "surface")]
        light, dark = block(r"Capa 2[^\n]*\n:root"), block(r':root\[data-theme="dark"\]')
        self.assertEqual(dark, block(r':root:not\(\[data-theme="light"\]\)'))
        for name, th in (("claro", light), ("oscuro", dark)):
            for a, b in text:
                self.assertGreaterEqual(ratio(PRIMS[th[a]], PRIMS[th[b]]), 4.5, f"{name} {a}/{b}")
            for a, b in ui:
                self.assertGreaterEqual(ratio(PRIMS[th[a]], PRIMS[th[b]]), 3.0, f"{name} {a}/{b}")

    def test_sin_hex(self):
        self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b", CSS[END:]), [])


if __name__ == "__main__":
    unittest.main()
