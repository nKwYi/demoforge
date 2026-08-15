"""打包最终 ZIP — 匹配官方 demo 结构 + 离线 e2e 可跑通"""
import os
import zipfile
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
TIMESTAMP = datetime.now().strftime("%Y%m%d-%H%M")
ZIP_PATH = PARENT / f"demoforge-submission-{TIMESTAMP}.zip"

EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".git", "_trash_debug"}
EXCLUDE_FILES = {".DS_Store"}
EXCLUDE_PREFIXES = ("_dbg", "dbg", "_smoke_out", "_check", "_compare", "_html", "_add_", "build_zip")
EXCLUDE_SUFFIXES = (".pyc", ".pyo", ".tmp", ".bak")

count_files = 0
total_size = 0
with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        parts = rel.parts
        if any(part in EXCLUDE_DIRS for part in parts):
            continue
        if rel.name in EXCLUDE_FILES:
            continue
        if any(rel.name.startswith(pre) for pre in EXCLUDE_PREFIXES):
            continue
        if rel.suffix in EXCLUDE_SUFFIXES:
            continue
        arcname = Path("demoforge") / rel
        z.write(p, arcname.as_posix())
        count_files += 1
        total_size += p.stat().st_size

print(f"=== ZIP 包打包完成 ===")
print(f"  文件数: {count_files}")
print(f"  原始大小: {total_size/1024:.1f} KB")
print(f"  输出: {ZIP_PATH}")
print(f"  ZIP 大小: {ZIP_PATH.stat().st_size/1024:.1f} KB")
print()
print(f"解压后:`cd demoforge && python smoke.py && python e2e_runner.py`")
