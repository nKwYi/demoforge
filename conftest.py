"""
conftest.py (项目根)

策略：把 hyphenated 目录（skill-xxx/）的 __init__.py 注册为 package。
加载完 __init__.py 后，强制把 SkillError 统一（让 m._core.SkillError == m.SkillError），
避免 Python import 系统的双类对象问题。
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS_DIR = ROOT / "skills"


def _register_skill_aliases():
    if not SKILLS_DIR.is_dir():
        return
    for entry in sorted(SKILLS_DIR.iterdir()):
        if not entry.is_dir() or not entry.name.startswith("skill-"):
            continue
        underscored = entry.name.replace("-", "_")
        init_py = entry / "__init__.py"
        if not init_py.is_file():
            continue
        if underscored in sys.modules:
            continue
        spec = importlib.util.spec_from_file_location(
            underscored,
            init_py,
            submodule_search_locations=[str(entry)],
        )
        if spec is None or spec.loader is None:
            continue
        mod = importlib.util.module_from_spec(spec)
        sys.modules[underscored] = mod
        try:
            spec.loader.exec_module(mod)
        except Exception as e:
            print(f"[conftest] load {underscored} failed: {e}", file=sys.stderr)
            sys.modules.pop(underscored, None)
            continue

        # 关键修复：把 mod 上所有子模块的 SkillError 统一指向 mod.SkillError
        unified = getattr(mod, "SkillError", None)
        print(f"[conftest] {underscored} loaded, unified={unified}, has _core={hasattr(mod, '_core')}", file=sys.stderr)
        if unified is not None and hasattr(mod, "_core"):
            print(f"[conftest] before assign: m._core.SkillError id={id(mod._core.SkillError)} m.SkillError id={id(unified)}", file=sys.stderr)
            mod._core.SkillError = unified
            print(f"[conftest] after assign: same? {mod._core.SkillError is unified}", file=sys.stderr)
        if not hasattr(mod, "core") and hasattr(mod, "_core"):
            mod.core = mod._core
        core_name = f"{underscored}.core"
        if core_name not in sys.modules and hasattr(mod, "_core"):
            sys.modules[core_name] = mod._core
        if underscored == "skill_design_system_gen":
            print(f"[conftest] mod id={id(mod)} m._core id={id(mod._core)}", file=sys.stderr)


_register_skill_aliases()

