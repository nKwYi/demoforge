"""
vercel.py
=========

Vercel / 阿里云 Edge 部署适配层(全部 mock,不真调 CLI)。

真实实现要做的事:
    - 调用 `vercel deploy --prod` 或阿里云 edge CLI
    - 解析 stdout 拿最终 URL
    - 把构建日志转发到 log sink
    - 处理超时、配额、限流

mock 阶段只模拟:
    - 生成确定性的 URL(同 repo+branch 永远同 URL)
    - 假装「克隆 → 装依赖 → 构建 → 部署 → 上线」5 步,产出伪日志
    - 支持通过 config 注入失败,用于测试回退链

回退链由 core.py 负责,本模块只暴露单一 deploy 函数。
"""
from __future__ import annotations

import hashlib
import logging
import time
from typing import Any

logger = logging.getLogger(__name__)


class DeployError(Exception):
    """部署失败的统一异常类型。core.py 捕获后走回退/降级逻辑。"""


def _gen_url(repo_url: str, branch: str, platform: str, project_slug: str = "app") -> str:
    """根据 repo+branch 派生确定性 URL。"""
    h = hashlib.sha1(f"{repo_url}::{branch}".encode("utf-8")).hexdigest()[:8]
    if platform == "vercel":
        return f"https://{project_slug}-{h}.vercel.app"
    if platform == "aliyun_edge":
        return f"https://{project_slug}-{h}.edge.aliyuncs.com"
    raise DeployError(f"unknown platform: {platform}")


def _common_logs(
    platform: str, repo_url: str, branch: str, framework: str
) -> list[str]:
    return [
        f"[{platform}] → git clone {repo_url} (branch={branch})",
        f"[{platform}] → framework detected: {framework}",
        f"[{platform}] → installing dependencies (mock)...",
        f"[{platform}] → building production bundle (mock)...",
    ]


def deploy_to_vercel(
    repo_url: str,
    branch: str,
    framework: str,
    env_vars: dict[str, str],
    config: dict[str, Any],
) -> tuple[str, list[str]]:
    """Mock 一次 Vercel 部署。返回 (preview_url, build_logs)。"""
    if config.get("mock_fail_vercel"):
        raise DeployError("vercel: simulated timeout after 60s")

    time.sleep(0.05)  # 模拟真实部署的短暂耗时
    project_slug = config.get("project_slug") or _slug_from_repo(repo_url)
    url = _gen_url(repo_url, branch, "vercel", project_slug=project_slug)
    logs = _common_logs("vercel", repo_url, branch, framework)
    env_count = len(env_vars or {})
    logs.append(f"[vercel] → injecting {env_count} env var(s)")
    logs.append(f"[vercel] → deploying to edge (mock)")
    logs.append(f"[vercel] ✓ live at {url}")
    logger.info("vercel deploy ok: %s", url)
    return url, logs


def deploy_to_aliyun_edge(
    repo_url: str,
    branch: str,
    framework: str,
    env_vars: dict[str, str],
    config: dict[str, Any],
) -> tuple[str, list[str]]:
    """Mock 一次阿里云 Edge 部署。返回 (preview_url, build_logs)。"""
    if config.get("mock_fail_aliyun"):
        raise DeployError("aliyun: simulated quota exhausted")

    time.sleep(0.05)
    project_slug = config.get("project_slug") or _slug_from_repo(repo_url)
    url = _gen_url(repo_url, branch, "aliyun_edge", project_slug=project_slug)
    logs = _common_logs("aliyun", repo_url, branch, framework)
    env_count = len(env_vars or {})
    logs.append(f"[aliyun] → uploading to OSS with {env_count} env var(s)")
    logs.append(f"[aliyun] → syncing to edge nodes (mock)")
    logs.append(f"[aliyun] ✓ live at {url}")
    logger.info("aliyun deploy ok: %s", url)
    return url, logs


def _slug_from_repo(repo_url: str) -> str:
    """从 git URL 提取 project slug（默认 'app'，可被 config.project_slug 覆盖）。"""
    if not isinstance(repo_url, str) or not repo_url:
        return "app"
    # git@github.com:foo/bar.git → bar
    last = repo_url.rstrip("/").rsplit("/", 1)[-1]
    if last.endswith(".git"):
        last = last[:-4]
    # 取合法 slug 字符
    slug = "".join(c if c.isalnum() or c == "-" else "-" for c in last.lower())
    return slug or "app"


# 平台 → 部署函数的映射。core.py 通过 PLATFORMS[platform](...) 调用。
PLATFORMS: dict[str, Any] = {
    "vercel": deploy_to_vercel,
    "aliyun_edge": deploy_to_aliyun_edge,
}


def fallback_for(platform: str) -> str | None:
    """给定首选平台,返回回退平台。若无回退,返回 None。"""
    chain = {
        "vercel": "aliyun_edge",
        "aliyun_edge": "vercel",
    }
    return chain.get(platform)
