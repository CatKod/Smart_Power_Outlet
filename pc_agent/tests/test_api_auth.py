"""Test cho lớp xác thực API (A-8-6) — `pc_agent.api.server`.

Tập trung vào chính sách:
  - bind loopback   -> GET **không** cần token (kể cả khi config còn token sót);
  - bind ngoài LAN -> token **bắt buộc**; thiếu token -> fail-closed (401);
  - POST            -> luôn cần token hợp lệ khi token đã được cấu hình.

Bối cảnh lỗi (2026-11-26): cài lại service bằng `-ApiHost 127.0.0.1` sau khi
từng chạy `-ApiHost 0.0.0.0` vẫn trả 401 vì token cũ còn nằm trong
`config.json` — `_authorized()` kiểm tra token TRƯỚC khi kiểm tra vùng tin
cậy. Test bên dưới chốt lại hành vi đúng.
"""

from __future__ import annotations

import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from pc_agent.api.server import AgentServer  # noqa: E402
from pc_agent.config import AgentConfig  # noqa: E402
from pc_agent.core.state import StateStore  # noqa: E402


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
class _DummyStore:
    """Store tối giản — chỉ cần `stats()` cho `/api/health`."""

    def stats(self):
        return {"samples": 0, "open_events": 0}


def _make_server(host: str, port: int, token):
    """Dựng AgentServer với host/token cho trước, chưa start."""
    cfg = AgentConfig(api_host=host, api_port=port, api_token=token)
    state = StateStore()
    return AgentServer(cfg, state, _DummyStore(), host=host, port=port)


def _free_port() -> int:
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _request(url: str, method: str = "GET", token=None, json_body=None):
    """Trả (status_code, body_text). Không raise khi 4xx."""
    data = None
    headers = {}
    if json_body is not None:
        import json as _json
        data = _json.dumps(json_body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


@pytest.fixture()
def running_server():
    """Yield factory: khởi động server trên loopback với (token) rồi dừng."""
    servers = []

    def _factory(token, host="127.0.0.1"):
        port = _free_port()
        srv = _make_server(host, port, token)
        srv.start()
        servers.append(srv)
        return srv, f"http://127.0.0.1:{port}"

    yield _factory

    for srv in servers:
        srv.stop()


# --------------------------------------------------------------------------- #
# 1) Loopback: token KHÔNG bắt buộc
# --------------------------------------------------------------------------- #
def test_loopback_get_without_token_ok(running_server):
    """Bind loopback, config KHÔNG có token -> GET trả 200."""
    srv, base = running_server(token=None)
    status, _ = _request(f"{base}/api/status")
    assert status == 200


def test_loopback_get_with_stale_token_ok(running_server):
    """Bind loopback nhưng config còn token sót -> GET vẫn 200 (không 401)."""
    srv, base = running_server(token="stale-token-43-chars-abcdefghijklmnopqrstuv")
    status, _ = _request(f"{base}/api/status")
    assert status == 200, "token sót không được khoá nham API local"


def test_loopback_dashboard_ok(running_server):
    """Trang dashboard `/` phải mở được không cần token khi bind loopback."""
    srv, base = running_server(token="stale-token-43-chars-abcdefghijklmnopqrstuv")
    status, _ = _request(f"{base}/")
    assert status == 200


def test_loopback_auth_required_flag_false(running_server):
    """`public_config()['auth_required']` phải False khi bind loopback."""
    srv, base = running_server(token="stale-token-43-chars-abcdefghijklmnopqrstuv")
    status, body = _request(f"{base}/api/config")
    assert status == 200
    assert '"auth_required": false' in body.lower()


# --------------------------------------------------------------------------- #
# 2) LAN: token BẮT BUỘC
# --------------------------------------------------------------------------- #
def test_lan_requires_token(running_server):
    """Bind ngoai localhost -> GET khong token phai 401."""
    srv, base = running_server(token=None, host="0.0.0.0")
    status, _ = _request(f"{base}/api/status")
    assert status == 401


def test_lan_requires_correct_token(running_server):
    """Bind ngoai localhost -> token sai phai 401, token dung phai 200."""
    srv, base = running_server(token="correct-token-value", host="0.0.0.0")
    assert _request(f"{base}/api/status")[0] == 401
    assert _request(f"{base}/api/status", token="wrong-token")[0] == 401
    assert _request(f"{base}/api/status", token="correct-token-value")[0] == 200


def test_lan_query_token_accepted_for_get(running_server):
    """GET chap nhan token trong query string (de mo dashboard bang link)."""
    srv, base = running_server(token="correct-token-value", host="0.0.0.0")
    status, _ = _request(f"{base}/api/status?token=correct-token-value")
    assert status == 200


def test_lan_health_is_public(running_server):
    """`/api/health` luon cong khai — monitor khong can giu token."""
    srv, base = running_server(token="correct-token-value", host="0.0.0.0")
    status, _ = _request(f"{base}/api/health")
    assert status == 200


# --------------------------------------------------------------------------- #
# 3) POST: luon can token hop le khi token da duoc cau hinh
# --------------------------------------------------------------------------- #
def test_post_requires_token_even_on_loopback(running_server):
    """Bind loopback NHUNG da co token -> POST phai co header Bearer."""
    srv, base = running_server(token="correct-token-value")
    status, _ = _request(f"{base}/api/config", method="POST", json_body={})
    assert status == 401


def test_post_with_token_ok(running_server):
    """POST voi header Bearer hop le -> 200."""
    srv, base = running_server(token="correct-token-value")
    status, _ = _request(
        f"{base}/api/config", method="POST",
        token="correct-token-value", json_body={},
    )
    assert status == 200


def test_post_query_token_rejected(running_server):
    """Query `?token=` khong duoc cho POST — chi header moi hop le."""
    srv, base = running_server(token="correct-token-value")
    status, _ = _request(
        f"{base}/api/config?token=correct-token-value",
        method="POST", json_body={},
    )
    assert status == 401


# --------------------------------------------------------------------------- #
# 4) is_loopback: hành vi nền tảng
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("host", ["127.0.0.1", "127.0.0.53", "localhost", "::1", ""])
def test_is_loopback_true(host):
    from pc_agent.auth import is_loopback
    assert is_loopback(host) is True


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "192.168.1.8"])
def test_is_loopback_false(host):
    from pc_agent.auth import is_loopback
    assert is_loopback(host) is False
