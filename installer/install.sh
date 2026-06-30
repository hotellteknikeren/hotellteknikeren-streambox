#!/usr/bin/env bash
set -euo pipefail

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL_DIR="/opt/hotellteknikeren-streambox"
RUN_USER="${SUDO_USER:-pi}"
SERVICE_TEMPLATE_REL="services/streambox.service"
SERVICE_TARGET="/etc/systemd/system/streambox.service"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Please run as root: sudo ./installer/install.sh" >&2
  exit 1
fi

if ! id "${RUN_USER}" >/dev/null 2>&1; then
  echo "User '${RUN_USER}' does not exist. Set SUDO_USER correctly or create the user first." >&2
  exit 1
fi

if ! apt-cache show python3.12 >/dev/null 2>&1; then
  echo "python3.12 package is not available in current apt sources." >&2
  echo "Use a Raspberry Pi OS Lite release/repository that provides Python 3.12." >&2
  exit 1
fi

CHROMIUM_PACKAGE="chromium-browser"
if ! apt-cache show "${CHROMIUM_PACKAGE}" >/dev/null 2>&1; then
  CHROMIUM_PACKAGE="chromium"
fi

echo "Installing apt dependencies..."
apt-get update
apt-get install -y \
  python3.12 \
  xserver-xorg \
  x11-xserver-utils \
  xinit \
  openbox \
  unclutter \
  "${CHROMIUM_PACKAGE}" \
  rsync

echo "Configuring Xorg wrapper permissions..."
mkdir -p /etc/X11
cat >/etc/X11/Xwrapper.config <<'EOF'
allowed_users=anybody
needs_root_rights=yes
EOF

echo "Installing project into ${INSTALL_DIR}..."
mkdir -p "${INSTALL_DIR}"
rsync -a --delete \
  --exclude ".git" \
  --exclude ".venv" \
  --exclude "__pycache__" \
  "${SOURCE_DIR}/" "${INSTALL_DIR}/"

chmod +x "${INSTALL_DIR}/installer/install.sh"
chmod +x "${INSTALL_DIR}/scripts/start_streambox.sh"
chmod +x "${INSTALL_DIR}/player/streambox.py"
chown -R "${RUN_USER}:${RUN_USER}" "${INSTALL_DIR}"

echo "Installing systemd service..."
if [[ ! -f "${INSTALL_DIR}/${SERVICE_TEMPLATE_REL}" ]]; then
  echo "Service template not found: ${INSTALL_DIR}/${SERVICE_TEMPLATE_REL}" >&2
  exit 1
fi

sed \
  -e "s|__INSTALL_DIR__|${INSTALL_DIR}|g" \
  -e "s|__RUN_USER__|${RUN_USER}|g" \
  "${INSTALL_DIR}/${SERVICE_TEMPLATE_REL}" > "${SERVICE_TARGET}"

systemctl daemon-reload
systemctl enable streambox.service
systemctl restart streambox.service

echo "Installation complete."
echo "Check service status with: sudo systemctl status streambox.service"
