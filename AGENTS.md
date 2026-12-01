# AGENTS.md · PP19 Zapier → n8n

## Comandos
Python: `D:\ClaudeBrain\Videos\Hacer Dinero Digital\proyectos\jeiperd-core\.venv\Scripts\python.exe`

| Qué | Comando |
|---|---|
| Generar flujos | `python -m migra.n8n_gen` |
| Verificación completa | `python scripts/verify.py` (usa Docker si responde; `--sin-docker` para saltarlo) |
| Solo flujos | `python scripts/test_flows.py` (`--dejar-arriba` deja el laboratorio corriendo) |
| Laboratorio a mano | `docker compose -f infra/compose.lab.yml up -d` → n8n en 127.0.0.1:5678, simulador en 127.0.0.1:8000 |
| Sitio | `python scripts/build_site.py` |
| Pruebas | `python -m unittest discover -s tests -t .` |
| Desplegar | `git push` a `main` (Vercel `pp19-zapier-a-n8n`, Root Directory `site`) |

Puertos: 4350–4359 (sitio local), 5678 y 8000 (laboratorio).

## Reglas
- Nada sale a terceros sin aprobación: los flujos con `approval` en `SPEC` deben tener Wait + "Solo si aprobado" antes del envío (lo vigilan las pruebas).
- Credenciales y secretos solo en n8n o en `infra/.env` del servidor; nunca en el repositorio ni en los JSON de flujos.
- Scripts del servidor: probar siempre con `--dry-run`; nunca ejecutarlos en la máquina de Jeremy ni en WSL sin `--dry-run`.
- n8n fijado a 3.4.1; actualizar solo tras pasar el laboratorio.
- No inventar precios de Zapier: la calculadora usa la factura del cliente.
