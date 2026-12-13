# Phase 2 Two-VM Deployment Runbook (`192.168.4.0/24`)

## 1. Network Addressing (`XX = 04` from `BSAI25004`)
- **Host (Laptop):** `192.168.4.1` (Host-Only adapter, hypervisor DHCP disabled)
- **VM1 (`bsai25004-web`):** `192.168.4.10/24`, no gateway — Nginx (`:80`) serving `/var/www/app`
- **VM2 (`bsai25004-api`):** `192.168.4.20/24`, no gateway — Gunicorn (`192.168.4.20:8000`) + PostgreSQL (`127.0.0.1:5432`)

## 2. VM2 Setup (`bsai25004-api`)
1. Apply `netplan-vm2-api.yaml` and run `sudo netplan apply`.
2. Configure PostgreSQL (`listen_addresses = 'localhost'` and `127.0.0.1/32 scram-sha-256`).
3. Copy `elpizarron-api.service` to `/etc/systemd/system/`, then run:
   `sudo systemctl daemon-reload && sudo systemctl enable --now elpizarron-api`

## 3. VM1 Setup (`bsai25004-web`)
1. Apply `netplan-vm1-web.yaml` and add `192.168.4.20 api.lab.local` to `/etc/hosts`.
2. Copy `frontend/dist/*` to `/var/www/app/`.
3. Enable `nginx-lab.conf` in `/etc/nginx/sites-enabled/lab` and reload Nginx.

## 4. Verification Checklist
- `ip addr`, `ip route`, `ip neigh`, `ping` both ways, and `ping api.lab.local` from VM1
- `sudo ss -tulnp` on both VMs (`:80` on VM1; `192.168.4.20:8000` and `127.0.0.1:5432` on VM2)
- `curl http://192.168.4.10/api/v1/health` and `curl http://192.168.4.10/api/v1/whoami`
- Reboot both VMs and verify automatic service recovery

## 5. Automation Scripts
- **VM2 Setup:** `bash deploy/vm/setup-vm2-api.sh`
- **VM1 Setup:** `bash deploy/vm/setup-vm1-web.sh`
- **End-to-End Check:** `bash deploy/vm/verify-phase2.sh 192.168.4.10 192.168.4.20`
- **Diagnostics:** See `deploy/vm/troubleshooting.md` for common Netplan, Nginx, and PostgreSQL fixes.
