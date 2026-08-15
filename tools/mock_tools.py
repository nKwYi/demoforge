"""Local mock tool implementations for DemoForge.

These mirror the HTTP endpoints exposed by `mock_tool_server.py`. They are
also importable from the local e2e runner so unit tests and offline
pipelines can drive the same business logic.
"""
from __future__ import annotations

import json
import time
import hashlib
import random
import string
from pathlib import Path
from typing import Any, Dict, List, Optional

SCENARIOS_DIR = Path(__file__).resolve().parent.parent / "scenarios"


def list_scenarios() -> List[Dict[str, str]]:
    """Return the list of available scenario ids and titles."""
    out: List[Dict[str, str]] = []
    if not SCENARIOS_DIR.is_dir():
        return out
    for p in sorted(SCENARIOS_DIR.glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            out.append({
                "scenario_id": data.get("id") or p.stem,
                "title": data.get("title", ""),
            })
        except Exception:
            continue
    return out


def load_scenario(scenario_id: str) -> Dict[str, Any]:
    """Load a scenario JSON by id. Falls back to empty dict when missing."""
    path = SCENARIOS_DIR / f"{scenario_id}.json"
    if not path.is_file():
        return {"error": f"unknown scenario_id: {scenario_id}"}
    return json.loads(path.read_text(encoding="utf-8"))


class LocalMockTools:
    """Per-scenario instance backing the HTTP mock tool gateway."""

    def __init__(self, scenario_id: str) -> None:
        self.scenario_id = scenario_id
        self.scenario = load_scenario(scenario_id)
        self._deployments: Dict[str, Dict[str, Any]] = {}

    # ----- brief -----
    def get_scenario(self) -> Dict[str, Any]:
        return self.scenario

    def list_preferences(self) -> Dict[str, Any]:
        return self.scenario.get("preferences", {})

    # ----- reference -----
    STYLE_PRESETS = [
        "minimalist", "glassmorphism", "neomorphism", "flat",
        "brutalist", "skeuomorphic", "material", "ios17",
    ]

    def list_styles(self) -> List[Dict[str, str]]:
        return [{"id": s, "label": s.title()} for s in self.STYLE_PRESETS]

    COMPONENT_LIBRARY = [
        "Button", "Input", "Select", "Checkbox", "Switch", "RadioGroup",
        "Card", "List", "Table", "DataTable", "Tabs", "Accordion",
        "Modal", "Drawer", "Tooltip", "Toast", "Avatar", "Badge",
        "Form", "Progress", "Chart", "Video", "Map", "Calendar",
    ]

    def list_components(self) -> List[str]:
        return list(self.COMPONENT_LIBRARY)

    # ----- database / data model -----
    def list_data_models(self) -> List[Dict[str, Any]]:
        return self.scenario.get("data_models", [])

    # ----- probe / screenshot -----
    def check_endpoint(self, endpoint: str = "/") -> Dict[str, Any]:
        slug = self.scenario.get("expected_delivery", {}).get("vercel_slug", "demo")
        return {
            "endpoint": endpoint,
            "status": "ok",
            "latency_ms": random.randint(80, 240),
            "preview_url": f"https://{slug}-staging.example.com{endpoint}",
        }

    def capture_screenshot(self, url: str = "") -> Dict[str, Any]:
        return {
            "url": url,
            "width": 1440,
            "height": 900,
            "png_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgAAIAAAUAAeImBZsAAAAASUVORK5CYII=",
            "captured_at": time.time(),
        }

    # ----- repo / ci / hosting -----
    def commit_files(self, files: List[Dict[str, Any]], branch: str = "main") -> Dict[str, Any]:
        sha = hashlib.sha256(
            (branch + str(time.time())).encode("utf-8")
        ).hexdigest()[:7]
        return {
            "branch": branch,
            "commit_sha": sha,
            "file_count": len(files),
            "committed_at": time.time(),
        }

    def run_ci(self, branch: str = "main") -> Dict[str, Any]:
        return {
            "branch": branch,
            "pipeline_id": "ci-" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8)),
            "stages": [
                {"name": "lint", "status": "ok"},
                {"name": "build", "status": "ok"},
                {"name": "typecheck", "status": "ok"},
            ],
            "status": "ok",
            "duration_seconds": random.uniform(45, 120),
        }

    def deploy(self, project: str = "") -> Dict[str, Any]:
        slug = self.scenario.get("expected_delivery", {}).get("vercel_slug", "demo")
        hash_suffix = hashlib.sha256(
            (project + str(time.time())).encode("utf-8")
        ).hexdigest()[:8]
        preview_url = f"https://{slug}-{hash_suffix}.vercel.app"
        info = {
            "preview_url": preview_url,
            "deploy_time_seconds": round(random.uniform(20, 45), 1),
            "platform": "vercel",
        }
        self._deployments[preview_url] = info
        return info

    def list_deployments(self) -> List[Dict[str, Any]]:
        return list(self._deployments.values())
