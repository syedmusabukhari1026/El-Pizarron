# Phase 2 Two-VM Troubleshooting Guide

## 1. Host-Only Interface Name Mismatch
- Run `ip link` to confirm whether the second NIC is named `enp0s8`, `ens37`, or `eth1`.
- Update the interface name in `/etc/netplan/00-installer-config.yaml` and run `sudo netplan apply`.

## 2. 502 Bad Gateway from Nginx on VM1
- Verify `192.168.4.20 api.lab.local` resolves via `getent hosts api.lab.local`.
- Check Gunicorn status on VM2: `sudo systemctl status elpizarron-api` and `sudo ss -tulnp | grep 8000`.
- Ensure Gunicorn binds to `192.168.4.20:8000` (not `127.0.0.1:8000`).

## 3. PostgreSQL Authentication Errors on VM2
- Confirm `listen_addresses = 'localhost'` in `postgresql.conf`.
- Confirm `127.0.0.1/32` uses `scram-sha-256` in `pg_hba.conf`, then run `sudo systemctl restart postgresql`.
