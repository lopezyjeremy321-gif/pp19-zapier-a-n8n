#!/usr/bin/env bash
# Auditoría rápida del servidor (solo lectura). Imprime OK/FALLA por control y termina con código 1 si algo falla.
set -uo pipefail
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "OK    $1"; else echo "FALLA $1"; fail=1; fi; }

check "SSH sin root"                 "sshd -T | grep -qi '^permitrootlogin no'"
check "SSH sin contraseñas"          "sshd -T | grep -qi '^passwordauthentication no'"
check "Firewall activo"              "ufw status | grep -q 'Status: active'"
check "Solo 22/80/443 abiertos"      "[ \"\$(ufw status | grep -E 'ALLOW' | grep -vE '^(22|80|443)(/tcp)?( \\(v6\\))? ' | wc -l)\" -eq 0 ]"
check "fail2ban protege SSH"         "fail2ban-client status sshd"
check "Actualizaciones automáticas"  "grep -q 'Unattended-Upgrade \"1\"' /etc/apt/apt.conf.d/20auto-upgrades"
check "n8n no expuesto directo"      "! ss -ltn | grep -q ':5678 '"
check "Copia de las últimas 26 h"    "[ -n \"\$(rclone lsf --max-age 26h \"\${BACKUP_RCLONE_REMOTE:-x}/\" 2>/dev/null)\" ]"
exit $fail
