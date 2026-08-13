@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Starting wxdown-service...
echo WebSocket: ws://127.0.0.1:65001
echo mitmproxy proxy port: 8080
echo.
echo Keep this window open while using https://mp.sotool.top
echo.
mitmdump -s wxdown_service.py -q
pause

