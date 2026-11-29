"""Local-only HTTP server for the Essay Signal interface."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import os
from urllib.parse import urlparse

from .providers import PROVIDERS, available_providers
from .scoring import calculate_report

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "web" / "index.html").read_bytes()
MAX_BODY_BYTES = 512_000


class Handler(BaseHTTPRequestHandler):
    server_version = "EssaySignal/0.1"

    def log_message(self, format: str, *args: object) -> None:
        # Request bodies can contain essays; do not put request activity in console logs.
        return

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict[str, object]) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _is_local_request(self) -> bool:
        local_names = {"127.0.0.1", "localhost"}
        authority = urlparse("//" + self.headers.get("Host", ""))
        try:
            host_port = authority.port or 80
        except ValueError:
            return False
        if authority.hostname not in local_names or host_port != self.server.server_port:
            return False
        origin = self.headers.get("Origin")
        if origin:
            parsed = urlparse(origin)
            try:
                origin_port = parsed.port or 80
            except ValueError:
                return False
            return (
                parsed.scheme == "http"
                and parsed.hostname in local_names
                and origin_port == self.server.server_port
            )
        return True

    def do_GET(self) -> None:
        if not self._is_local_request():
            self._json(403, {"error": "本地服务只接受来自本机网页的请求。"})
            return
        path = urlparse(self.path).path
        if path == "/":
            self._send(200, HTML, "text/html; charset=utf-8")
            return
        if path == "/api/config":
            providers = available_providers()
            self._json(200, {
                "providers": providers,
                "default_primary": os.environ.get("ESSAY_SIGNAL_PRIMARY", ""),
                "default_secondary": os.environ.get("ESSAY_SIGNAL_SECONDARY", ""),
            })
            return
        self._json(404, {"error": "找不到这个页面。"})

    def do_POST(self) -> None:
        if not self._is_local_request():
            self._json(403, {"error": "本地服务只接受来自本机网页的请求。"})
            return
        if urlparse(self.path).path != "/api/analyze":
            self._json(404, {"error": "找不到这个接口。"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size <= 0 or size > MAX_BODY_BYTES:
                raise ValueError("essay 请求体为空或超过本地输入限制")
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict):
                raise ValueError("请求内容格式无效")
            text = payload.get("text")
            primary_id = payload.get("primary")
            secondary_id = payload.get("secondary")
            if not isinstance(text, str) or not text.strip():
                raise ValueError("请先粘贴 essay 最终稿。")
            if primary_id == secondary_id:
                raise ValueError("主检测器和交叉检查需要选择不同服务。")
            primary = PROVIDERS.get(primary_id)
            secondary = PROVIDERS.get(secondary_id)
            if primary is None or secondary is None:
                raise ValueError("所选检测服务尚未配置。")
            if not primary.primary_capable:
                raise ValueError("主检测器需要返回可定位的生成与辅助片段。")
            if not primary.ready() or not secondary.ready():
                raise ValueError("请先在本地服务配置所选检测器的 API key。")
            primary_result = primary.analyze(text)
            secondary_result = secondary.analyze(text)
            result = calculate_report(text, primary_result, secondary_result)
            self._json(200, result)
        except (ValueError, json.JSONDecodeError) as exc:
            self._json(400, {"error": str(exc)})
        except Exception:
            # Provider error details may contain submitted text or credentials.
            self._json(502, {"error": "外部检测服务未能完成请求。请检查服务配置或稍后重试。"})


def main() -> None:
    port = int(os.environ.get("PORT", "8765"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Essay Signal is running at http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

