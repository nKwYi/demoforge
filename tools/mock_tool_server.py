"""HTTP mock tool gateway for DemoForge.

Exposes a small set of HTTP endpoints under `/tools/{scenario_id}/{name}`
that Worker agents inside the AgentTeams Docker network can call. The
server is intentionally pure stdlib so the demo can run on a vanilla
Python 3.8+ install with no third-party packages.

Run:
    python3 tools/mock_tool_server.py --host 0.0.0.0 --port 18089

Health check:
    curl http://127.0.0.1:18089/health
    curl http://127.0.0.1:18089/scenarios
"""
from __future__ import annotations

import argparse
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Dict
from urllib.parse import unquote, urlparse

from mock_tools import LocalMockTools, list_scenarios


TOOL_STATES: Dict[str, LocalMockTools] = {}


def get_state(scenario_id: str) -> LocalMockTools:
    if scenario_id not in TOOL_STATES:
        TOOL_STATES[scenario_id] = LocalMockTools(scenario_id)
    return TOOL_STATES[scenario_id]


def call_tool(tools: LocalMockTools, name: str, payload: Dict[str, Any]) -> Any:
    handlers: Dict[str, Callable[[], Any]] = {
        "mock_brief.get_scenario": lambda: tools.get_scenario(),
        "mock_brief.list_preferences": lambda: tools.list_preferences(),
        "mock_reference.list_styles": lambda: tools.list_styles(),
        "mock_reference.list_components": lambda: tools.list_components(),
        "mock_database.list_models": lambda: tools.list_data_models(),
        "mock_probe.check_endpoint": lambda: tools.check_endpoint(
            payload.get("endpoint", "/")
        ),
        "mock_screenshot.capture": lambda: tools.capture_screenshot(payload.get("url", "")),
        "mock_repo.commit": lambda: tools.commit_files(
            payload.get("files", []), payload.get("branch", "main")
        ),
        "mock_ci.run": lambda: tools.run_ci(payload.get("branch", "main")),
        "mock_hosting.deploy": lambda: tools.deploy(payload.get("project", "")),
        "mock_hosting.list_deployments": lambda: tools.list_deployments(),
    }
    if name not in handlers:
        available = ", ".join(sorted(handlers))
        raise ValueError(f"unknown tool call '{name}', available: {available}")
    return handlers[name]()


class MockToolHandler(BaseHTTPRequestHandler):
    server_version = "DemoForgeMockToolGateway/0.1"

    def _send_json(self, status: int, body: Any) -> None:
        encoded = json.dumps(body, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:  # noqa: N802 (stdlib)
        path = urlparse(self.path).path
        if path == "/health":
            self._send_json(HTTPStatus.OK, {"status": "ok", "service": "demoforge-mock-gateway"})
            return
        if path == "/scenarios":
            self._send_json(HTTPStatus.OK, {"scenarios": list_scenarios()})
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": f"unknown GET path: {path}"})

    def do_POST(self) -> None:  # noqa: N802 (stdlib)
        path = urlparse(self.path).path
        parts = [unquote(p) for p in path.strip("/").split("/")]
        # Expected: /tools/{scenario_id}/{tool_name}.{function_name}
        if len(parts) != 3 or parts[0] != "tools":
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"error": f"path must be /tools/{{scenario_id}}/{{tool}}.{{fn}}, got {path}"},
            )
            return
        _, scenario_id, tool_fn = parts
        # Read body if any
        length = int(self.headers.get("Content-Length", "0") or "0")
        body_raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(body_raw.decode("utf-8") or "{}")
        except Exception:
            payload = {}
        try:
            tools = get_state(scenario_id)
            result = call_tool(tools, tool_fn, payload)
        except ValueError as e:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(e)})
            return
        except Exception as e:
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": repr(e)})
            return
        self._send_json(HTTPStatus.OK, {"scenario_id": scenario_id, "tool": tool_fn, "result": result})

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Keep stdout quiet but still informative
        print(f"[gateway] {self.address_string()} {format % args}")


def main() -> int:
    parser = argparse.ArgumentParser(description="DemoForge mock tool gateway")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=18089)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), MockToolHandler)
    print(f"[gateway] listening on http://{args.host}:{args.port}")
    print(f"[gateway] scenarios: {list_scenarios()}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[gateway] shutting down")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
