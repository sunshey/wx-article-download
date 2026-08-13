import base64
import hashlib
import html
import json
import os
import re
import socket
import struct
import threading
import time
from urllib.parse import parse_qs, urlencode, urlparse

import mitmproxy.http


HOST = "127.0.0.1"
WS_PORT = int(os.environ.get("WXDOWN_WS_PORT", "65001"))


class WebSocketHub:
    def __init__(self):
        self.clients = set()
        self.lock = threading.Lock()

    def start(self):
        thread = threading.Thread(target=self._serve, daemon=True)
        thread.start()
        print(f"wxdown-service WebSocket: ws://{HOST}:{WS_PORT}")

    def broadcast(self, payload):
        data = json.dumps(payload, ensure_ascii=False)
        frame = self._frame(data)
        with self.lock:
            clients = list(self.clients)
        for client in clients:
            try:
                client.sendall(frame)
            except OSError:
                self._remove(client)

    def _serve(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, WS_PORT))
        server.listen(20)
        while True:
            client, _ = server.accept()
            threading.Thread(target=self._handle, args=(client,), daemon=True).start()

    def _handle(self, client):
        try:
            request = client.recv(4096).decode("utf-8", errors="ignore")
            key_match = re.search(r"Sec-WebSocket-Key:\s*(.+)", request, re.I)
            if not key_match:
                client.close()
                return
            key = key_match.group(1).strip()
            accept = base64.b64encode(
                hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
            ).decode()
            response = (
                "HTTP/1.1 101 Switching Protocols\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                f"Sec-WebSocket-Accept: {accept}\r\n"
                "Access-Control-Allow-Origin: *\r\n\r\n"
            )
            client.sendall(response.encode())
            with self.lock:
                self.clients.add(client)
            while True:
                data = client.recv(1024)
                if not data:
                    break
        except OSError:
            pass
        finally:
            self._remove(client)

    def _remove(self, client):
        with self.lock:
            self.clients.discard(client)
        try:
            client.close()
        except OSError:
            pass

    def _frame(self, text):
        payload = text.encode("utf-8")
        length = len(payload)
        if length < 126:
            header = struct.pack("!BB", 0x81, length)
        elif length < 65536:
            header = struct.pack("!BBH", 0x81, 126, length)
        else:
            header = struct.pack("!BBQ", 0x81, 127, length)
        return header + payload


hub = WebSocketHub()
seen = {}


def query_value(parsed_url, name):
    return parse_qs(parsed_url.query).get(name, [None])[0]


def response_text(flow):
    try:
        return flow.response.get_text(strict=False) or ""
    except Exception:
        try:
            return flow.response.content.decode("utf-8", errors="ignore")
        except Exception:
            return ""


def find_value(text, names):
    for name in names:
        patterns = [
            rf"window\.{name}\s*=\s*(?:[\"']\s*\|\|\s*)?[\"']([^\"']*)[\"']",
            rf"var\s+{name}\s*=\s*(?:[\"']\s*\|\|\s*)?[\"']([^\"']*)[\"']",
            rf"{name}\s*:\s*[\"']([^\"']*)[\"']",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match and match.group(1):
                return html.unescape(match.group(1))
    return None


def extract_meta_url_params(body):
    patterns = [
        r"mp\.weixin\.qq\.com/s\?([^\"']*__biz=[^\"']+)",
        r"content=\"https://mp\.weixin\.qq\.com/s\?([^\"]*__biz=[^\"]+)\"",
        r"href=\"https://mp\.weixin\.qq\.com/s\?([^\"]*__biz=[^\"]+)\"",
    ]
    for pattern in patterns:
        match = re.search(pattern, body)
        if match:
            return parse_qs(html.unescape(match.group(1)).replace("&amp;", "&"))
    return {}


def extract_params(flow):
    parsed = urlparse(flow.request.url)
    if parsed.netloc != "mp.weixin.qq.com":
        return None
    if parsed.path != "/s" and not parsed.path.startswith("/s/"):
        return None

    body = response_text(flow)
    meta_params = extract_meta_url_params(body)
    params = {
        "__biz": query_value(parsed, "__biz") or find_value(body, ["biz", "__biz", "bizuin"]),
        "mid": query_value(parsed, "mid") or find_value(body, ["mid", "appmsgid"]),
        "idx": query_value(parsed, "idx") or find_value(body, ["idx", "itemidx"]),
        "sn": query_value(parsed, "sn") or find_value(body, ["sn"]),
        "uin": query_value(parsed, "uin") or find_value(body, ["uin"]),
        "key": query_value(parsed, "key") or find_value(body, ["key"]),
        "pass_ticket": query_value(parsed, "pass_ticket") or find_value(body, ["pass_ticket"]),
    }

    for key in ("__biz", "mid", "idx", "sn"):
        params[key] = params[key] or meta_params.get(key, [None])[0]

    if not params["__biz"]:
        return None
    return params


def build_url(params):
    filtered = {key: value for key, value in params.items() if value}
    return f"https://mp.weixin.qq.com/s?{urlencode(filtered)}"


def collect_set_cookie(flow):
    values = []
    try:
        values.extend(flow.response.headers.get_all("Set-Cookie"))
    except Exception:
        value = flow.response.headers.get("Set-Cookie")
        if value:
            values.append(value)
    return ", ".join(values)


class WxdownService:
    def load(self, loader):
        hub.start()

    def response(self, flow: mitmproxy.http.HTTPFlow):
        params = extract_params(flow)
        if not params:
            return

        set_cookie = collect_set_cookie(flow)
        if not set_cookie:
            return

        payload = {
            "url": build_url(params),
            "set_cookie": set_cookie,
            "timestamp": int(time.time() * 1000),
        }

        key = payload["url"] + "|" + set_cookie
        now = time.time()
        if seen.get(key, 0) + 2 > now:
            return
        seen[key] = now

        print(f"captured: {payload['url']}")
        hub.broadcast(payload)


addons = [WxdownService()]
