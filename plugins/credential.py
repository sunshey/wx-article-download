import json
import html
import hashlib
import os
import random
import re
import string
import threading
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import parse_qs, urlencode, urlparse

import mitmproxy.http

BAD_PARAM_VALUES = {"opt", "params", "stream_last_read_pos", "undefined", "null", "false", "true"}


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
            rf'window\.{name}\s*=\s*(?:[\'"]\s*\|\|\s*)?[\'"]([^\'"]*)[\'"]',
            rf'var\s+{name}\s*=\s*(?:[\'"]\s*\|\|\s*)?[\'"]([^\'"]*)[\'"]',
            rf'{name}\s*:\s*[\'"]([^\'"]*)[\'"]',
            rf'window\.{name}\s*=\s*([A-Za-z0-9_=\-+/]+)',
            rf'var\s+{name}\s*=\s*([A-Za-z0-9_=\-+/]+)',
            rf'{name}\s*:\s*([A-Za-z0-9_=\-+/]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match and match.group(1):
                return match.group(1).strip().rstrip(",;")
    return None


def is_usable_value(value):
    return (
        bool(value)
        and value.lower() not in BAD_PARAM_VALUES
        and "${" not in value
        and "}" not in value
        and "<" not in value
        and ">" not in value
    )


def is_downloadable_article_url(url):
    parsed = urlparse(url)
    if parsed.netloc != "mp.weixin.qq.com":
        return False
    if parsed.path != "/s" and not parsed.path.startswith("/s/"):
        return False

    query = parse_qs(parsed.query)
    for values in query.values():
        for value in values:
            if not is_usable_value(value):
                return False

    stable = all(query.get(key, [None])[0] for key in ("__biz", "mid", "idx", "sn"))
    temporary = any(query.get(key, [None])[0] for key in ("src", "signature", "chksm"))
    return stable or temporary


def temporary_biz_key(url):
    return f"temporary:{hashlib.sha1(url.encode('utf-8')).hexdigest()[:16]}"


def clean_text(value):
    if not value:
        return None
    value = html.unescape(value).strip()
    return value or None


def find_html_decode_value(text, names):
    for name in names:
        patterns = [
            rf'var\s+{name}\s*=\s*htmlDecode\(["\']([^"\']*)["\']\)',
            rf'window\.{name}\s*=\s*htmlDecode\(["\']([^"\']*)["\']\)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match and match.group(1):
                return clean_text(match.group(1))
    return None


def find_attr(text, attr):
    match = re.search(rf'{attr}=["\']([^"\']+)["\']', text)
    return clean_text(match.group(1)) if match else None


def find_tag_text(text, element_id):
    match = re.search(rf'id=["\']{element_id}["\'][^>]*>(.*?)</', text, re.S)
    if not match:
        return None
    value = re.sub(r'<[^>]+>', '', match.group(1))
    return clean_text(value)


def extract_account_meta(body):
    name = (
        find_html_decode_value(body, ["nickname"])
        or clean_text(find_value(body, ["nickname"]))
        or find_tag_text(body, "js_name")
        or find_attr(body, "data-nickname")
    )
    avatar = (
        clean_text(find_value(body, ["round_head_img", "hd_head_img", "head_img", "ori_head_img"]))
        or find_attr(body, "data-headimg")
        or find_attr(body, "data-src")
    )
    return name, avatar


def extract_params(flow):
    parsed = urlparse(flow.request.url)
    if parsed.netloc != "mp.weixin.qq.com":
        return None
    if parsed.path != "/s" and not parsed.path.startswith("/s/"):
        return None

    body = response_text(flow)
    meta_params = {}
    for pattern in [
        r'content=["\']https://mp\.weixin\.qq\.com/s\?([^"\']*__biz=[^"\']+)["\']',
        r'msg_link\s*=\s*["\']https://mp\.weixin\.qq\.com/s\?([^"\']*__biz=[^"\']+)["\']',
        r'link:\s*JsDecode\(["\']https://mp\.weixin\.qq\.com/s\?([^"\']*__biz=[^"\']+)["\']\)',
        r'href=["\']https://mp\.weixin\.qq\.com/s\?([^"\']*__biz=[^"\']+)["\']',
        r'mp\.weixin\.qq\.com/s\?([^"\']*__biz=[^"\']+)',
    ]:
        match = re.search(pattern, body)
        if match:
            candidate = parse_qs(
                match.group(1)
                .replace("&amp;", "&")
                .replace("\\x26amp;", "&")
                .replace("\\x26", "&")
            )
            if is_usable_value(candidate.get("__biz", [None])[0]):
                meta_params = candidate
                break

    params = {
        "__biz": meta_params.get("__biz", [None])[0] or query_value(parsed, "__biz") or find_value(body, ["biz", "__biz"]),
        "mid": meta_params.get("mid", [None])[0] or query_value(parsed, "mid") or find_value(body, ["mid"]),
        "idx": meta_params.get("idx", [None])[0] or query_value(parsed, "idx") or find_value(body, ["idx"]),
        "sn": meta_params.get("sn", [None])[0] or query_value(parsed, "sn") or find_value(body, ["sn"]),
        "uin": query_value(parsed, "uin") or find_value(body, ["uin"]),
        "key": query_value(parsed, "key") or find_value(body, ["key"]),
        "pass_ticket": query_value(parsed, "pass_ticket") or find_value(body, ["pass_ticket"]),
    }

    for key, value in list(params.items()):
        if value and not is_usable_value(value):
            params[key] = None

    if not params["__biz"]:
        meta = re.search(r'mp\.weixin\.qq\.com/s\?([^"\']*__biz=[^"\']+)', body)
        if meta:
            meta_params = parse_qs(meta.group(1).replace("&amp;", "&"))
            for key in ("__biz", "mid", "idx", "sn"):
                params[key] = params[key] or meta_params.get(key, [None])[0]

    if not all(params.get(key) for key in ("__biz", "mid", "idx", "sn")):
        if is_downloadable_article_url(flow.request.url):
            return {
                "__temporary": True,
                "biz": temporary_biz_key(flow.request.url),
                "url": flow.request.url,
            }
        return None
    return params


def build_url(params):
    if params.get("url"):
        return params["url"]
    filtered = {key: value for key, value in params.items() if value}
    return f"https://mp.weixin.qq.com/s?{urlencode(filtered)}"


class ExtractSetCookie:
    def __init__(self):
        self.cookies = {}

    def response(self, flow: mitmproxy.http.HTTPFlow):
        params = extract_params(flow)
        if not params:
            return

        biz = params.get("__biz") or params.get("biz")
        if not biz:
            return

        set_cookie = flow.response.headers.get("Set-Cookie")
        set_cookie = set_cookie or self.cookies.get(biz, {}).get("set_cookie") or ""

        body = response_text(flow)
        name, avatar = extract_account_meta(body)
        self.cookies[biz] = {
            "biz": biz,
            "url": build_url(params),
            "set_cookie": set_cookie,
            "name": name,
            "avatar": avatar,
            "html": body,
            "temporary": bool(params.get("__temporary")),
            "timestamp": int(time.time() * 1000),
        }
        with open("credentials.json", "w", encoding="utf-8") as file:
            json.dump(list(self.cookies.values()), file, indent=4, ensure_ascii=False)


addons = [ExtractSetCookie()]

session_key = "".join(random.choices(string.ascii_letters + string.digits, k=32))
print(f"本次会话密钥: {session_key}")


def start_http_server():
    class CustomHandler(SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
            super().end_headers()

        def do_OPTIONS(self):
            self.send_response(200)
            self.end_headers()

        def do_GET(self):
            auth_header = self.headers.get("Authorization")
            if auth_header != session_key:
                self.send_response(401)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                self.wfile.write(b"Unauthorized")
                return

            if self.path == "/authorize":
                self.send_response(200)
                self.end_headers()
                return
            if self.path == "/credentials":
                if not os.path.exists("credentials.json"):
                    self.send_response(200)
                    self.send_header("Content-type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(b"[]")
                    return
                self.path = "/credentials.json"
                return SimpleHTTPRequestHandler.do_GET(self)

            self.send_response(403)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(b"Forbidden")

    httpd = HTTPServer(("", 8088), CustomHandler)
    httpd.serve_forever()


threading.Thread(target=start_http_server, daemon=True).start()
