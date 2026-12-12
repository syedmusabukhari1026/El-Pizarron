#!/usr/bin/env bash
set -euo pipefail

# Provision VM1 (bsai25004-web @ 192.168.4.10) for Nginx SPA + /api/ reverse proxy
sudo apt-get update
sudo apt-get install -y nginx

if ! grep -q "api.lab.local" /etc/hosts; then
  echo "192.168.4.20    api.lab.local" | sudo tee -a /etc/hosts > /dev/null
fi

sudo mkdir -p /var/www/app
sudo cp -r /opt/el-pizarron/frontend/dist/* /var/www/app/
sudo chown -R www-data:www-data /var/www/app

sudo cp /opt/el-pizarron/deploy/vm/nginx-lab.conf /etc/nginx/sites-available/lab
sudo rm -f /etc/nginx/sites-enabled/default
sudo ln -sf /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab

sudo nginx -t
sudo systemctl enable --now nginx
sudo systemctl reload nginx
