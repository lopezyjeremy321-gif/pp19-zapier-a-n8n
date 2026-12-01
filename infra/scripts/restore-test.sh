#!/usr/bin/env bash
# Prueba de restauración (mensual): baja la última copia, la descifra con la clave PRIVADA y la restaura en un
# Postgres desechable; cuenta los flujos restaurados. Una copia que no se ha restaurado nunca no es una copia.
# Uso: ./restore-test.sh --key /ruta/clave-privada-age.txt [--dry-run]
set -euo pipefail
cd "$(dirname "$0")/.."
DRY=0; KEY=""
while [[ $# -gt 0 ]]; do case "$1" in --key) KEY="$2"; shift 2 ;; --dry-run) DRY=1; shift ;; *) exit 2 ;; esac; done
[[ -n "$KEY" ]] || { echo "falta --key" >&2; exit 2; }
set -a; [[ -f .env ]] && . ./.env; set +a
: "${BACKUP_RCLONE_REMOTE:?falta BACKUP_RCLONE_REMOTE}"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"; docker rm -f pp19-restore >/dev/null 2>&1 || true' EXIT
run() { if [[ $DRY -eq 1 ]]; then echo "[dry-run] $*"; else eval "$@"; fi; }

LAST="$( [[ $DRY -eq 1 ]] && echo n8n-backup-DEMO.tar.age || rclone lsf "$BACKUP_RCLONE_REMOTE/" | sort | tail -n1 )"
run "rclone copy '$BACKUP_RCLONE_REMOTE/$LAST' '$WORK/'"
run "age -d -i '$KEY' '$WORK/$LAST' | tar -C '$WORK' -xf -"
run "docker run -d --name pp19-restore -e POSTGRES_PASSWORD=restore -e POSTGRES_DB=n8n -e POSTGRES_USER=n8n postgres:17.12-alpine"
run "until docker exec pp19-restore pg_isready -U n8n >/dev/null 2>&1; do sleep 2; done"
run "docker exec -i pp19-restore pg_restore -U n8n -d n8n --no-owner < '$WORK/n8n.dump'"
run "docker exec pp19-restore psql -U n8n -d n8n -tAc 'select count(*) from workflow_entity'"
echo "ok: restauración probada desde $LAST"
