"""
Shim module: 让 `from skills.skill_design_system_gen import run` 工作。

实际实现位于 `skills/skill-design-system-gen/`（目录名带连字符匹配 SKILL.md），
连字符不是合法的 Python 标识符，所以用本文件桥接到下划线命名空间。

正常使用请通过：
    from skills.skill_design_system_gen import run, SkillError
"""

from __future__ import annotations
import importlib.util as _ilu
import os as _os
import sys as _sys
import types as _types


_HERE = _os.path.dirname(_os.path.abspath(__file__))
_PKG_DIR = _os.path.join(_HERE, "skill-design-system-gen")


def _bootstrap() -> types.ModuleType:
    """把 skill-design-system-gen/ 下的源码注册成一个虚拟包，注入 sys.modules。"""
    real_name = "_demoforge_dsg_impl"
    if real_name in _sys.modules:
        return _sys.modules[real_name]

    pkg = _types.ModuleType(real_name)
    pkg.__path__ = [_PKG_DIR]
    _sys.modules[real_name] = pkg

    # 按依赖顺序加载子模块
    for sub in ("tokens", "components", "tailwind_gen", "core"):
        path = _os.path.join(_PKG_DIR, f"{sub}.py")
        spec = _ilu.spec_from_file_location(f"{real_name}.{sub}", path)
        if spec is None or spec.loader is None:
            raise ImportError(f"cannot load {sub} from {path}")
        mod = _ilu.module_from_spec(spec)
        _sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        setattr(pkg, sub, mod)

    return pkg


_pkg = _bootstrap()

run = _pkg.core.run
SkillError = _pkg.core.SkillError
validate_input = _pkg.core.validate_input
handle_failure = _pkg.core.handle_failure

# 也提供 submodules 方便调试
tokens = _pkg.tokens
components = _pkg.components
tailwind_gen = _pkg.tailwind_gen
core = _pkg.core

__all__ = [
    "run",
    "SkillError",
    "validate_input",
    "handle_failure",
    "tokens",
    "components",
    "tailwind_gen",
    "core",
]
__version__ = "1.0.0"
