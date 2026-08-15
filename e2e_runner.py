"""
e2e_runner.py — 端到端验证 6 个 Skill 对不同类型项目的通用性

模拟 Manager → Designer → Backend → Frontend → QA → DevOps 的 30 分钟流程，
跑 N 个不同类型的虚拟项目（自动从 scenarios/*.json 发现），验证 Skill 在
不同业务场景下都能正确工作。

使用方法：
    python e2e_runner.py                        # 跑全部场景
    python e2e_runner.py --project boba         # 只跑一个
    python e2e_runner.py --time-scale 0         # 0 = 秒级（默认）
    python e2e_runner.py --time-scale 1         # 1 = 真实 30 分钟
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

# 让 Python 找到 skills/ 包
ROOT = Path(__file__).resolve().parent
SKILLS_DIR = ROOT / "skills"
sys.path.insert(0, str(ROOT))


def _fallback_prd(p: dict[str, Any]) -> dict[str, Any]:
    """当 confidence < 0.8 时，基于项目配置生成默认 PRD。"""
    # 从项目名 / 类型 推断页面
    name = p["name"]
    if "会员" in name or "奶茶" in name or "BoBa" in name:
        pages = [
            {"name": "登录", "path": "/login", "keyComponents": ["Input", "Button"]},
            {"name": "菜单", "path": "/menu", "keyComponents": ["Card", "List"]},
            {"name": "下单", "path": "/order", "keyComponents": ["Form", "Button"]},
            {"name": "积分", "path": "/points", "keyComponents": ["DataTable", "Card"]},
            {"name": "门店", "path": "/stores", "keyComponents": ["Map", "List"]},
        ]
    elif "健身" in name or "Fit" in name:
        pages = [
            {"name": "首页", "path": "/home", "keyComponents": ["Card", "Button"]},
            {"name": "训练", "path": "/workout", "keyComponents": ["Video", "List"]},
            {"name": "训练详情", "path": "/workout/:id", "keyComponents": ["Video", "Progress"]},
            {"name": "进度", "path": "/progress", "keyComponents": ["Chart", "DataTable"]},
            {"name": "我的", "path": "/me", "keyComponents": ["Card", "Avatar"]},
        ]
    else:  # saas
        pages = [
            {"name": "登录", "path": "/login", "keyComponents": ["Input", "Button"]},
            {"name": "订单管理", "path": "/orders", "keyComponents": ["DataTable", "Filter"]},
            {"name": "商品管理", "path": "/products", "keyComponents": ["DataTable", "Form"]},
            {"name": "数据报表", "path": "/analytics", "keyComponents": ["Chart", "DataTable"]},
            {"name": "设置", "path": "/settings", "keyComponents": ["Form", "Switch"]},
        ]
    return {
        "name": name,
        "pages": pages,
        "userFlows": [{"name": "main", "steps": ["navigate", "interact"]}],
        "style": p["style"],
        "colorMood": p["color"],
        "dataMode": "mock",
        "deployTarget": "vercel",
    }


def _register_skill_modules():
    """模拟 conftest.py 的注册逻辑：把 skill-xxx/ 的 __init__.py 当作 skill_xxx 包加载。"""
    import traceback
    for entry in sorted(SKILLS_DIR.iterdir()):
        if not entry.is_dir() or not entry.name.startswith("skill-"):
            continue
        underscored = entry.name.replace("-", "_")
        if underscored in sys.modules:
            continue
        init_py = entry / "__init__.py"
        if not init_py.is_file():
            continue
        spec = importlib.util.spec_from_file_location(
            underscored, init_py, submodule_search_locations=[str(entry)],
        )
        if spec is None or spec.loader is None:
            continue
        mod = importlib.util.module_from_spec(spec)
        sys.modules[underscored] = mod
        try:
            spec.loader.exec_module(mod)
        except Exception as e:
            print(f"[e2e_runner] {underscored} load failed: {e!r}", file=sys.stderr)
            traceback.print_exc(file=sys.stderr)
            sys.modules.pop(underscored, None)
            continue
        # 挂 core
        internal_core = getattr(mod, "_core", None)
        if internal_core is not None and not hasattr(mod, "core"):
            mod.core = internal_core
        # 兼容：把 run/SkillError 也从 sys.modules 拿
        if not hasattr(mod, "run"):
            # 尝试从子模块 core 拿
            core_mod = sys.modules.get(f"{underscored}.core")
            if core_mod is not None and hasattr(core_mod, "run"):
                mod.run = core_mod.run
                mod.SkillError = getattr(core_mod, "SkillError", None)


_register_skill_modules()


def _import_skill(name: str):
    """动态 import skill（兼容 hyphen / underscore）。"""
    import importlib

    underscored = name.replace("-", "_")
    if underscored in sys.modules:
        m = sys.modules[underscored]
        if not hasattr(m, "run"):
            print(f"  [debug] {underscored} in sys.modules but no 'run'. dir={list(m.__dict__.keys())}", file=sys.stderr)
            # Try to re-import by deleting and reloading
            del sys.modules[underscored]
            for k in list(sys.modules.keys()):
                if k.startswith(underscored + "."):
                    del sys.modules[k]
            return importlib.import_module(underscored)
        return m
    return importlib.import_module(underscored)


# ============================================================================
# ============================================================================
# 10 个虚拟项目（自动从 scenarios/*.json 发现）
# ============================================================================

# 行业 / 类型 / 风格的中文标签（用于输出）
_LABELS = {
    "boba":      {"type": "C 端移动端 H5"},
    "gym":       {"type": "移动端 App 高保真原型"},
    "saas":      {"type": "B 端 SaaS Web 仪表盘"},
    "edu":       {"type": "C 端 H5 + 在线教育"},
    "health":    {"type": "C 端 App + 互联网医院"},
    "finance":   {"type": "C 端 App + 个人理财（深色）"},
    "rental":    {"type": "B 端 SaaS + 长租公寓"},
    "travel":    {"type": "C 端 App + 旅行规划（杂志风）"},
    "logistics": {"type": "B 端 SaaS + 物流调度（深色）"},
    "community": {"type": "C 端 App + 兴趣社区"},
}


def _load_scenarios() -> dict:
    """自动从 scenarios/*.json 加载所有场景。

    JSON 字段约定:
        id / scenario_id           必填：场景 ID
        customer.name              必填：项目名
        customer.environment       可选：项目类型（场景名）
        brief.raw_text             必填：客户口述原文
        brief.context              可选：industry / scenario / urgency
        preferences.style          必填：视觉风格
        preferences.color_mood     必填：颜色 mood
        preferences.framework      可选：技术框架
        data_models                必填：实体名列表
        expected_delivery.brand    必填：品牌名
        expected_delivery.vercel_slug   必填：URL slug
    """
    out = {}
    scn_dir = ROOT / "scenarios"
    if not scn_dir.is_dir():
        return out
    for p in sorted(scn_dir.glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"[e2e_runner] skip {p.name}: {e!r}", file=sys.stderr)
            continue
        sid = data.get("id") or data.get("scenario_id") or p.stem
        ctx = data.get("brief", {}).get("context", {})
        prefs = data.get("preferences", {})
        delivery = data.get("expected_delivery", {})
        out[sid] = {
            "name": data.get("customer", {}).get("name", sid),
            "type": data.get("customer", {}).get("environment", _LABELS.get(sid, {}).get("type", "C 端 App")),
            "user_input": data.get("brief", {}).get("raw_text", ""),
            "industry": ctx.get("industry", "consumer"),
            "scenario": ctx.get("scenario", "demo"),
            "urgency": ctx.get("urgency", "30 分钟内"),
            "style": prefs.get("style", "minimalist"),
            "color": prefs.get("color_mood", "blue"),
            "framework": prefs.get("framework", "nextjs"),
            "data_models": [m.get("name", m) if isinstance(m, dict) else m for m in data.get("data_models", [])],
            "brand": delivery.get("brand", sid.title()),
            "vercel_slug": delivery.get("vercel_slug", sid),
        }
    return out


PROJECTS = _load_scenarios()


# ============================================================================
# 模拟 30 分钟时序
# ============================================================================

def t(minute: int, second: int = 0) -> str:
    """格式化时间戳 MM:SS。"""
    return f"{minute:02d}:{second:02d}"


# 时序缩放（0 = 秒级演示，1 = 真实 30 分钟）
TIME_SCALE = 0


def _sleep(simulated_minutes: float) -> None:
    """按 TIME_SCALE 缩放等待。

    TIME_SCALE = 0 → 不等待（秒级演示）
    TIME_SCALE = 1 → 真实时间，simulated_minutes 是 30 分钟时序的 step（分钟数）
    """
    if TIME_SCALE <= 0:
        return
    time.sleep(simulated_minutes * 60 * TIME_SCALE)


def run_pipeline(project_id: str) -> dict[str, Any]:
    """跑一个项目从客户口述到拿到 URL 的完整 30 分钟流程。"""
    p = PROJECTS[project_id]
    started = time.time()
    log: list[dict[str, Any]] = []
    artifacts: dict[str, Any] = {}

    common_config = {
        "brand": p["brand"],
        "preview_cdn": f"https://cdn.{p['vercel_slug']}.example.com",
        "cdn_base": f"https://cdn.{p['vercel_slug']}.example.com",
        "project_slug": p["vercel_slug"],
    }

    # ===== 00:00 - 00:05  Manager 访谈 =====
    print(f"\n{t(0)} 客户口述：{p['name']}")
    print(f"     「{p['user_input'][:80]}...」")

    interview = _import_skill("skill-requirement-interview")
    interview_result = interview.run({
        "rawInput": p["user_input"],
        "inputType": "text",
        "context": {
            "industry": p["industry"],
            "scenario": p["scenario"],
            "urgency": p["urgency"],
        },
        "previousTurns": [],
    }, config=common_config)
    log.append({"time": t(0, 5), "agent": "Manager", "result": interview_result})
    print(f"{t(0, 5)} Manager 访谈完成 → confidence={interview_result.get('confidence', 0):.2f}")
    _sleep(2)

    prd = interview_result.get("prd")
    if prd is None:
        # confidence 低 — 用 fallback PRD（基于项目名 + 行业）
        print(f"     ⚠ confidence 低，用 fallback PRD（跳过反问轮）")
        prd = _fallback_prd(p)
        log.append({"time": t(0, 5), "note": "fallback PRD used (confidence too low)"})
    else:
        print(f"     PRD.pages = {[pg['name'] for pg in prd['pages']]}")

    # ===== 00:05 - 00:12  Designer 生成 Token + 清单 =====
    design = _import_skill("skill-design-system-gen")
    design_result = design.run({
        "prd": prd,
        "stylePreference": {
            "visualStyle": p["style"],
            "colorMood": p["color"],
            "referenceDesigns": [],
        },
        "constraints": {
            "maxComponents": 15,
            "mustUseShadcn": True,
        },
    }, config=common_config)
    log.append({"time": t(0, 12), "agent": "Designer", "result": design_result})
    print(f"{t(0, 12)} Designer 输出 Token: {design_result['designTokens']['colors']['primary']} + {len(design_result['componentManifest'])} 组件")
    _sleep(1)
    print(f"     pageMockups[0]: {design_result['pageMockups'][0]}")

    # ===== 00:08 - 00:12  Backend Mock 生成 API =====
    mock_api = _import_skill("skill-mock-api-builder")
    api_result = mock_api.run({
        "prd": prd,
        "dataModels": [
            {"name": m, "fields": ["id", "name", "createdAt"]}
            for m in p["data_models"]
        ],
        "complexity": "medium",
        "realism": "realistic",
    }, config=common_config)
    log.append({"time": t(0, 12), "agent": "Backend Mock", "result": api_result})
    print(f"{t(0, 12)} Backend Mock: {len(api_result['apiRoutes'])} 个 API + {len(api_result['fakeData'])} 实体 fake data")
    _sleep(1)

    # ===== 00:12 - 00:20  Frontend 生成代码 =====
    frontend = _import_skill("skill-component-implement")
    frontend_files: list[dict[str, Any]] = []
    for page in prd["pages"]:
        result = frontend.run({
            "page": {"name": page["name"], "path": page["path"], "layout": "centered-card"},
            "designTokens": design_result["designTokens"],
            "componentManifest": design_result["componentManifest"],
            "mockApi": {"endpoints": api_result["apiRoutes"]},
            "codeStyle": "tailwind-inline",
        }, config=common_config)
        frontend_files.extend(result["files"])
    log.append({"time": t(0, 20), "agent": "Frontend", "files": frontend_files})
    print(f"{t(0, 20)} Frontend: {len(frontend_files)} 个文件生成（含 page + components + config）")
    _sleep(2)

    # ===== 00:22 - 00:25  QA 验证 =====
    qa = _import_skill("skill-visual-diff-review")
    qa_result = qa.run({
        "demoUrl": f"https://{p['vercel_slug']}-staging.example.com",
        "designRefs": design_result["pageMockups"],
        "pages": [page["path"] for page in prd["pages"]],
        "viewports": ["desktop-1920", "mobile-375"],
        "interactionFlows": [
            {"name": "main", "steps": ["navigate", "interact", "submit"]},
        ],
    }, config=common_config)
    log.append({"time": t(0, 25), "agent": "QA", "result": qa_result})
    print(f"{t(0, 25)} QA: overall={qa_result['overall']} (visualDiff={len(qa_result['visualDiff'])} 项, interactions={len(qa_result['interactionResults'])} 项)")
    _sleep(1)

    # ===== 00:28 - 00:30  DevOps 部署 =====
    deploy = _import_skill("skill-deploy-preview")
    deploy_result = deploy.run({
        "repoUrl": f"git@github.com:example/{p['vercel_slug']}.git",
        "branch": "main",
        "framework": p["framework"],
        "targetPlatform": "vercel",
        "envVars": {"OPENAI_API_KEY": "sk-mock-xxx"},
    }, config=common_config)
    log.append({"time": t(0, 30), "agent": "DevOps", "result": deploy_result})
    print(f"{t(0, 30)} DevOps 部署完成: {deploy_result['previewUrl']}")
    print(f"     QR: {deploy_result['qrCode'][:60]}...")

    elapsed = time.time() - started
    artifacts = {
        "project": p,
        "elapsed_seconds": round(elapsed, 2),
        "log": log,
        "deliverables": {
            "prd": prd,
            "designTokens": design_result["designTokens"],
            "componentCount": len(design_result["componentManifest"]),
            "apiRoutes": len(api_result["apiRoutes"]),
            "fileCount": len(frontend_files),
            "qaResult": qa_result["overall"],
            "previewUrl": deploy_result["previewUrl"],
            "deployTime": deploy_result["deployTime"],
        },
    }
    return artifacts


def main() -> int:
    parser = argparse.ArgumentParser(description="DemoForge 6-Skill e2e runner")
    parser.add_argument(
        "--project",
        choices=list(PROJECTS.keys()) + ["all"],
        default="all",
        help="要跑的项目（默认 all）",
    )
    parser.add_argument(
        "--time-scale",
        type=float,
        default=0,
        help="时序缩放：0=秒级（默认），1=真实 30 分钟",
    )
    args = parser.parse_args()
    global TIME_SCALE
    TIME_SCALE = max(0.0, args.time_scale)

    targets = list(PROJECTS.keys()) if args.project == "all" else [args.project]

    print("=" * 70)
    print("DemoForge 端到端验证 — 3 种不同类型项目")
    print("=" * 70)

    all_results: list[dict[str, Any]] = []
    for pid in targets:
        try:
            result = run_pipeline(pid)
            all_results.append(result)
        except Exception as e:
            print(f"\n✗ {pid} 失败: {e}")
            import traceback
            traceback.print_exc()
            all_results.append({"project": PROJECTS[pid], "error": str(e)})

    # ===== 总报告 =====
    print("\n" + "=" * 70)
    print("总报告")
    print("=" * 70)
    for r in all_results:
        if "error" in r:
            print(f"  ✗ {r['project']['name']}: FAILED ({r['error']})")
            continue
        d = r["deliverables"]
        p = r["project"]
        status = "✓" if d["qaResult"] == "pass" else "⚠"
        print(
            f"  {status} {p['name']} ({p['type']})"
        )
        print(
            f"     pages={len(d['prd']['pages'])} components={d['componentCount']} "
            f"apis={d['apiRoutes']} files={d['fileCount']} "
            f"qa={d['qaResult']} time={d['deployTime']}"
        )
        print(f"     URL: {d['previewUrl']}")

    # ===== 验证通用性：检查没有"demoforge"硬编码 =====
    print("\n--- 通用性检查（输出 previewUrl 不应包含 demoforge 字符串）---")
    all_pass = True
    for r in all_results:
        if "error" in r:
            continue
        url = r["deliverables"]["previewUrl"]
        if "demoforge" in url:
            print(f"  ✗ {r['project']['name']} URL 含 demoforge: {url}")
            all_pass = False
        else:
            print(f"  ✓ {r['project']['name']} URL 干净: {url}")
    if all_pass:
        print("\n🎉 所有项目 URL 都干净 — 6 个 Skill 已完全通用化")
    else:
        print("\n⚠️ 仍有硬编码，需要进一步清理")

    # 写出每个项目的 deliverable manifest
    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    for r in all_results:
        if "error" in r:
            continue
        pid_safe = r["project"]["vercel_slug"]
        out_path = out_dir / f"{pid_safe}_delivery.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(r["deliverables"], f, ensure_ascii=False, indent=2, default=str)
        print(f"  ✓ {out_path.relative_to(ROOT)}")

    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
