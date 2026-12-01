// Calculadora de ahorro Zapier → n8n. Misma fórmula que migra/inventory.py:savings().
// Usa la factura real del cliente; no inventa precios de Zapier.
(function () {
  "use strict";
  var form = document.getElementById("calc");
  if (!form) return;
  var ES = document.documentElement.lang === "es";
  var $ = function (id) { return document.getElementById(id); };
  var money = function (n) { return (n < 0 ? "−$" : "$") + Math.abs(Math.round(n)).toLocaleString(ES ? "es-DO" : "en-US"); };
  var T = ES ? {
    good: ["Conviene", "Recuperas la migración en {p} meses."],
    warn: ["Dudoso", "Tarda {p} meses en pagarse. Solo conviene si tu volumen va a crecer o si necesitas los datos en tu propio servidor."],
    bad: ["No migres todavía", "Con esta factura, n8n autoalojado te costaría más que Zapier. Quédate en Zapier y vuelve a calcular si sube."],
    rows: ["Zapier en 12 meses", "n8n en 12 meses (servidor + plan + migración)", "Diferencia en 12 meses", "Ahorro mensual después de migrar"]
  } : {
    good: ["Worth it", "The migration pays for itself in {p} months."],
    warn: ["Borderline", "It takes {p} months to pay off. Only worth it if your volume will grow or you need the data on your own server."],
    bad: ["Don't migrate yet", "With this bill, self-hosted n8n would cost you more than Zapier. Stay on Zapier and recalculate if it grows."],
    rows: ["Zapier over 12 months", "n8n over 12 months (server + plan + migration)", "Difference over 12 months", "Monthly saving after migrating"]
  };
  function calc() {
    var z = Math.max(0, +$("zapier").value || 0), v = Math.max(0, +$("vps").value || 0), c = Math.max(0, +$("care").value || 0), m = Math.max(0, +$("migration").value || 0);
    var before = z * 12, after = (v + c) * 12 + m, monthly = z - v - c, payback = monthly > 0 ? m / monthly : null;
    var kind = monthly <= 0 ? "bad" : payback <= 12 ? "good" : "warn";
    var box = $("verdict");
    box.className = "verdict " + kind;
    $("v-tag").textContent = T[kind][0];
    $("v-text").textContent = T[kind][1].replace("{p}", payback !== null ? payback.toFixed(1) : "—");
    var vals = [money(before), money(after), money(before - after), money(monthly)];
    var dl = $("v-rows"); dl.textContent = "";
    T.rows.forEach(function (label, i) { var dt = document.createElement("dt"), dd = document.createElement("dd"); dt.textContent = label; dd.textContent = vals[i]; dl.appendChild(dt); dl.appendChild(dd); });
  }
  form.addEventListener("input", calc);
  form.addEventListener("submit", function (e) { e.preventDefault(); calc(); });
  calc();
})();
