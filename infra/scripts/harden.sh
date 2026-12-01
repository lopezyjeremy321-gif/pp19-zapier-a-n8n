#!/usr/bin/env bash
# Endurecimiento de un VPS Ubuntu 22.04/24.04 para n8n. Ejecutar como root UNA vez, con consola del proveedor abierta.
# Uso: sudo ./harden.sh --user deploy --pubkey "ssh-ed25519 AAAA..." [--dry-run]
# Hace: usuario sin root con sudo, SSH solo con llave (sin root ni contraseña), firewall (22, 80, 443),
#       actualizaciones de seguridad automáticas, fail2ban para SSH, Docker oficial.
set -euo pipefail

DRY=0; USER_NAME=""; PUBKEY=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --user) USER_NAME="$2"; shift 2 ;;
    --pubkey) PUBKEY="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "opción desconocida: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$USER_NAME" && -n "$PUBKEY" ]] || { echo "faltan --user y --pubkey" >&2; exit 2; }
[[ "$PUBKEY" =~ ^ssh-(ed25519|rsa)\  ]] || { echo "--pubkey no parece una llave pública SSH" >&2; exit 2; }

run() { if [[ $DRY -eq 1 ]]; then echo "[dry-run] $*"; else eval "$@"; fi; }

echo "== 1. Paquetes y actualizaciones automáticas de seguridad"
run "apt-get update -y"
run "DEBIAN_FRONTEND=noninteractive apt-get install -y ufw fail2ban unattended-upgrades ca-certificates curl age rclone"
run "dpkg-reconfigure -f noninteractive unattended-upgrades"

echo "== 2. Usuario sin root con llave SSH"
run "id -u '$USER_NAME' >/dev/null 2>&1 || adduser --disabled-password --gecos '' '$USER_NAME'"
run "usermod -aG sudo '$USER_NAME'"
run "install -d -m 700 -o '$USER_NAME' -g '$USER_NAME' /home/$USER_NAME/.ssh"
run "printf '%s\n' '$PUBKEY' > /home/$USER_NAME/.ssh/authorized_keys"
run "chown '$USER_NAME:$USER_NAME' /home/$USER_NAME/.ssh/authorized_keys && chmod 600 /home/$USER_NAME/.ssh/authorized_keys"

echo "== 3. SSH: sin root, sin contraseñas"
run "install -d /etc/ssh/sshd_config.d"
run "printf '%s\n' 'PermitRootLogin no' 'PasswordAuthentication no' 'KbdInteractiveAuthentication no' 'PubkeyAuthentication yes' 'MaxAuthTries 3' 'X11Forwarding no' > /etc/ssh/sshd_config.d/99-hardening.conf"
run "sshd -t && systemctl reload ssh"

echo "== 4. Firewall: solo 22, 80 y 443"
run "ufw default deny incoming && ufw default allow outgoing"
run "ufw allow 22/tcp && ufw allow 80/tcp && ufw allow 443/tcp"
run "ufw --force enable"

echo "== 5. fail2ban para SSH"
run "printf '%s\n' '[sshd]' 'enabled = true' 'maxretry = 5' 'bantime = 1h' > /etc/fail2ban/jail.d/sshd.local"
run "systemctl enable --now fail2ban && systemctl restart fail2ban"

echo "== 6. Docker (repositorio oficial)"
run "curl -fsSL https://get.docker.com -o /tmp/get-docker.sh && sh /tmp/get-docker.sh"
run "usermod -aG docker '$USER_NAME'"

echo "Listo. Antes de cerrar esta sesión, abre OTRA y comprueba que entras como $USER_NAME con tu llave."
