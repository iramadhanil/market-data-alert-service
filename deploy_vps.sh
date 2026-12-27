#!/usr/bin/env bash
# Install the bot as a systemd service on Ubuntu or Debian (Python 3.10+).
# Run it from a clone of this repository: bash deploy_vps.sh
set -euo pipefail

SERVICE=ihsg-bot
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

sudo apt-get update
sudo apt-get install -y python3 python3-venv
python3 -m venv venv
venv/bin/pip install --quiet -r requirements.txt

if [[ ! -f .env ]]; then
    read -rsp "Telegram bot token: " BOT_TOKEN && echo
    read -rp "Telegram chat ID: " CHAT_ID
    read -rsp "iTick API key (empty for Yahoo Finance): " ITICK_KEY && echo
    (
        umask 077 # only this user can read the secrets
        printf 'TELEGRAM_BOT_TOKEN=%s\nTELEGRAM_CHAT_ID=%s\nITICK_API_KEY=%s\n' \
            "$BOT_TOKEN" "$CHAT_ID" "$ITICK_KEY" >.env
    )
fi

sudo tee "/etc/systemd/system/$SERVICE.service" >/dev/null <<EOF
[Unit]
Description=IHSG market-data alert bot
Wants=network-online.target
After=network-online.target

[Service]
User=$USER
WorkingDirectory=$DIR
ExecStart=$DIR/venv/bin/python main.py
Restart=always
RestartSec=10
Environment=PYTHONUNBUFFERED=1
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable "$SERVICE"
sudo systemctl restart "$SERVICE"

echo "Running. Logs: journalctl -u $SERVICE -f"
