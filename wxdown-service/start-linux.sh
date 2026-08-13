#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
echo "Starting wxdown-service..."
echo "WebSocket: ws://127.0.0.1:65001"
echo "mitmproxy proxy port: 8080"
mitmdump -s wxdown_service.py -q
