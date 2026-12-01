#!/usr/bin/env bash
# Copia cifrada fuera del servidor: volcado de Postgres + datos de n8n → tar → age (clave pública) → rclone.
# El servidor solo tiene la clave PÚBLICA: una copia robada no se puede leer sin la privada (guardada fuera).
# Uso (cron diario): ./backup.sh [--dry-run]   Lee infra/.env (BACKUP_AGE_RECIPIENT, BACKUP_RCLONE_REMOTE).
set -euo pipefail
cd "$(dirname "$0")/.."
DRY=0; [[ "${1:-}" == "--dry-run" ]] && DRY=1
set -a; [[ -f .env ]] && . ./.env; set +a
: "${BACKUP_AGE_RECIPIENT:?falta BACKUP_AGE_RECIPIENT en .env}" "${BACKUP_RCLONE_REMOTE:?falta BACKUP_RCLONE_REMOTE en .env}"

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
OUT="n8n-backup-$STAMP.tar.age"
run() { if [[ $DRY -eq 1 ]]; then echo "[dry-run] $*"; else eval "$@"; fi; }

run "docker compose exec -T postgres pg_dump -U n8n -d n8n --format=custom > '$WORK/n8n.dump'"
run "docker compose run --rm --no-deps -v '$WORK':/out n8n sh -c 'tar -C /home/node/.n8n -czf /out/n8n-data.tgz .'"
run "tar -C '$WORK' -cf - n8n.dump n8n-data.tgz | age -r '$BACKUP_AGE_RECIPIENT' > '$WORK/$OUT'"
run "rclone copy '$WORK/$OUT' '$BACKUP_RCLONE_REMOTE/'"
run "rclone delete --min-age 30d '$BACKUP_RCLONE_REMOTE/'"   # retención: 30 días
echo "ok: $OUT"
