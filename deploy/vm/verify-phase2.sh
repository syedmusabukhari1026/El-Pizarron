#!/usr/bin/env bash
set -euo pipefail

WEB_IP="${1:-192.168.4.10}"
API_IP="${2:-192.168.4.20}"

echo "=== 1. Interface & Routing Check ==="
ip -brief addr
ip route

echo "=== 2. ICMP Reachability ==="
ping -c 2 "$WEB_IP"
ping -c 2 "$API_IP"

echo "=== 3. HTTP Health & Proxy Header Verification ==="
curl -sS "http://${WEB_IP}/api/v1/health" && echo ""
curl -sS "http://${WEB_IP}/api/v1/whoami" && echo ""

echo "=== 4. SPA Fallback Route Check (/tactics) ==="
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://${WEB_IP}/tactics")
echo "GET http://${WEB_IP}/tactics -> HTTP ${HTTP_CODE}"
