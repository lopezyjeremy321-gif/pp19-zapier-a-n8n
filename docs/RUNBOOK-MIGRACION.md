# Runbook · migración de Zapier a n8n autoalojado

## 0. Antes de empezar
- Autorización escrita del cliente y acceso a: Zapier (lectura del historial de tareas), cuentas de las apps, proveedor del VPS (cuenta del CLIENTE), dominio.
- Calcular con la factura real (`web/calc.js` o `migra.inventory.savings`). Si no conviene, decirlo y no migrar.

## 1. Inventario (día 1)
- Exportar la lista de Zaps y el historial de tareas de 30 días → `lab/zaps.json` del cliente.
- `python -c "from migra.inventory import plan; ..."` → tareas/mes, nodos de n8n, equivalencias, flujos con aprobación.
- Marcar con el cliente qué Zaps envían a terceros (clientes, proveedores): irán con aprobación humana.

## 2. Servidor (día 2)
1. VPS Ubuntu 24.04 en la cuenta del cliente. Consola del proveedor abierta.
2. `sudo ./infra/scripts/harden.sh --user deploy --pubkey "ssh-ed25519 ..."` (probar antes con `--dry-run`).
3. Abrir una segunda sesión SSH como `deploy` ANTES de cerrar la primera.
4. `cp infra/.env.example infra/.env`; generar `POSTGRES_PASSWORD` y `N8N_ENCRYPTION_KEY` con `openssl rand -hex 32`. Guardar la clave de cifrado en el gestor de contraseñas del cliente (sin ella no se pueden leer las credenciales guardadas en n8n).
5. DNS: registro A de `N8N_DOMAIN` al VPS. `docker compose up -d` en `infra/`.
6. `./infra/scripts/audit.sh` → todo OK.

## 3. Copias (día 2)
- Generar par de claves `age` FUERA del servidor; en el servidor solo la pública (`BACKUP_AGE_RECIPIENT`).
- `rclone config` hacia un almacenamiento del cliente (otro proveedor).
- Cron diario: `0 3 * * * /home/deploy/infra/scripts/backup.sh`.
- `./restore-test.sh --key clave-privada.txt` → debe contar los flujos restaurados. Repetir cada mes.

## 4. Flujos (días 3–6)
- Importar las plantillas de `workflows/prod/` y completar credenciales en n8n (nunca en archivos).
- Flujo de alertas (Error Trigger) configurado como `errorWorkflow` de todos.
- Probar cada flujo con datos de ejemplo; los que envían a terceros, probar también aprobar y rechazar.

## 5. Corte en paralelo (semana 2)
- Ambos sistemas corren 7 días. En n8n, los flujos que envían a terceros quedan en aprobación; comparar resultados con Zapier cada día.
- Cambio Zap por Zap: encender en n8n → pausar en Zapier (no borrar).

## 6. Vuelta atrás
- Cualquier fallo: pausar el flujo en n8n y volver a encender el Zap (sigue intacto 30 días).
- Fallo del servidor: restaurar la última copia (`restore-test.sh` muestra el procedimiento) o volver a Zapier.

## 7. Cierre (día 30)
- Si todo funcionó 30 días: el cliente cancela Zapier. Entregar: accesos, `.env` en su gestor de contraseñas, este runbook y el informe de pruebas.
