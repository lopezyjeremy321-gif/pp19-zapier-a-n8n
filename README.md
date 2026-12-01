# Zapier → n8n autoalojado (PP19) · servidor endurecido y números honestos

Migración de Zaps a n8n en el servidor del cliente: inventario con tareas al mes y equivalencias, 12 flujos reconstruidos, **aprobación humana** antes de enviar a clientes o proveedores, flujo de **alertas de error**, servidor **endurecido** (firewall, SSH solo con llave, fail2ban, actualizaciones automáticas, HTTPS) y **copias cifradas fuera del servidor con prueba de restauración**. Incluye una calculadora que dice cuándo **no** conviene migrar.

Sitio: https://pp19-zapier-a-n8n.vercel.app/es/ (EN: https://pp19-zapier-a-n8n.vercel.app/)

> **Es una demo**: "Ferretería Los Alcarrizos" es un cliente ficticio; su factura de Zapier ($103,50/mes) y sus volúmenes son inventados para el ejemplo.

![Calculadora y caso](docs/capturas/escritorio-claro.png)
![Móvil oscuro](docs/capturas/movil-oscuro.png)

## Resultados medidos (`verificacion/resultados.json`)
| Medición | Resultado |
|---|---|
| 13 flujos (12 + alertas): estructura y código de cada paso ejecutado con datos de ejemplo (Node) | 13/13 |
| Prueba de punta a punta en **n8n 3.4.1 real** con Postgres 17 (webhook → aprobación → envío) | **12/12** |
| Nada sale antes de aprobar · rechazar bloquea el envío · error dispara alerta · sin trabajo el flujo se detiene | sí · sí · sí · sí |
| Scripts del servidor (sintaxis + simulación en Ubuntu/WSL, sin cambiar nada) | 8/8 |
| Calculadora: 4 facturas distintas, veredicto correcto | 4/4 |
| Accesibilidad (axe, EN/ES, claro y oscuro) | 0 violaciones |
| Pruebas unitarias | 10/10 |

**Lo que dicen los números del cliente demo:** 1.968 tareas al mes y una factura de $103,50. Sin mantenimiento, la migración ($800) se paga en 8,4 meses; con mantenimiento de $49/mes, el primer año sale $242 **más caro** que Zapier. Con facturas de $400/mes se recupera en ~5 meses. La calculadora lo muestra tal cual.

## Estructura
```
lab/zaps.json            inventario demo (12 Zaps)
migra/inventory.py       tareas/mes, nodos n8n, equivalencias, ahorro
migra/n8n_gen.py         genera workflows/lab (probables) y workflows/prod (plantillas con nodos reales)
mock/server.py           servicio simulado que registra cada llamada (laboratorio)
infra/                   docker-compose (n8n 3.4.1 + Postgres + Caddy), compose.lab.yml, scripts/ harden, backup, restore-test, audit
docs/                    runbook del corte, licencia n8n, contrato, textos para plataformas
```

## Cómo correrlo
```
pip install -r requirements.txt && python -m playwright install chromium
python -m migra.n8n_gen
python scripts/verify.py              # con Docker: incluye n8n real
python scripts/verify.py --sin-docker # sin Docker
python -m unittest discover -s tests -t .
```

Licencia de n8n: Sustainable Use License — cada cliente tiene su propia instancia ([docs/LICENCIA-N8N.md](docs/LICENCIA-N8N.md)).

Autor: Jeremy López · Jeiperd Solutions · English: [README.en.md](README.en.md) · Licencia MIT (este repositorio; n8n tiene su propia licencia)
