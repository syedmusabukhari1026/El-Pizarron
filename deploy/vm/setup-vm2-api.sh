#!/usr/bin/env bash
set -euo pipefail

# Provision VM2 (bsai25004-api @ 192.168.4.20) for FastAPI + Gunicorn + PostgreSQL
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip postgresql postgresql-contrib

sudo systemctl enable --now postgresql

cd /opt/el-pizarron/backend
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

sudo cp /opt/el-pizarron/deploy/vm/elpizarron-api.service /etc/systemd/system/elpizarron-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now elpizarron-api
sudo systemctl status elpizarron-api --no-pager
