"""独立 smoke test — 验证 6 个 Skill 都能 import（无需 pytest / Docker）

任何机器 + Python 3.8+ 都跑得通。提交后第一时间用这个验证环境。
"""
import importlib.util as _ilu
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def _register_skill_modules():
    """与 conftest.py 相同的加载逻辑（保证 e2e / smoke 都跑得通）"""
    for entry in sorted((ROOT / "skills").iterdir()):
        if not entry.is_dir() or not entry.name.startswith("skill-"):
            continue
        underscored = entry.name.replace("-", "_")
        if underscored in sys.modules:
            continue
        init_py = entry / "__init__.py"
        if not init_py.is_file():
            continue
        spec = _ilu.spec_from_file_location(
            underscored, init_py, submodule_search_locations=[str(entry)]
        )
        if spec is None or spec.loader is None:
            continue
        mod = _ilu.module_from_spec(spec)
        sys.modules[underscored] = mod
        try:
            spec.loader.exec_module(mod)
        except Exception as e:
            print(f"  FAIL {underscored}: {e!r}")
            sys.modules.pop(underscored, None)
            continue
        if not hasattr(mod, "core") and hasattr(mod, "_core"):
            mod.core = mod._core
        core_name = f"{underscored}.core"
        if core_name not in sys.modules and hasattr(mod, "_core"):
            sys.modules[core_name] = mod._core


_register_skill_modules()

print("=== DemoForge smoke test (no pytest, no Docker) ===")
ok = 0
for name in [
    "skill_requirement_interview",
    "skill_design_system_gen",
    "skill_component_implement",
    "skill_mock_api_builder",
    "skill_visual_diff_review",
    "skill_deploy_preview",
]:
    mod = sys.modules.get(name)
    if mod is None:
        print(f"  [MISS] {name} not loaded")
        continue
    has_run = hasattr(mod, "run")
    mark = "[OK]" if has_run else "[NO-RUN]"
    print(f"  {mark:8s}  {name:40s}  run={has_run}")
    if has_run:
        ok += 1

print()
print(f"{ok}/6 Skills importable from clean importlib (no pytest / no Docker)")
print("")

# 也验证 e2e_runner 自身能 import
print("=== e2e_runner.py 自身 ===")
try:
    spec = _ilu.spec_from_file_location("e2e_runner", ROOT / "e2e_runner.py")
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    print(f"  [OK]   e2e_runner imports OK")
    print(f"  [OK]   {len(mod.PROJECTS)} virtual projects: {list(mod.PROJECTS.keys())}")
    print(f"  [OK]   has run_pipeline: {hasattr(mod, 'run_pipeline')}")
except Exception as e:
    print(f"  [FAIL] e2e_runner {e!r}")

# 跑一个完整 e2e（最简单 case）
print()
print("=== mini e2e: boba project ===")
try:
    r = mod.run_pipeline("boba")
    d = r["deliverables"]
    print(f"  [OK]   pages={len(d['prd']['pages'])}  components={d['componentCount']}  apis={d['apiRoutes']}  files={d['fileCount']}")
    print(f"  [OK]   url={d['previewUrl']}")
    assert "demoforge" not in d["previewUrl"], "URL contains demoforge!"
    print("  [OK]   url clean (no demoforge)")
except Exception as e:
    print(f"  [FAIL] {e!r}")
