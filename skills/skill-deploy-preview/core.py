"""
core.py
=======

skill-deploy-preview 的主逻辑。

入口:
    run(input_data, config=None) -> dict

输入/输出契约详见同目录 SKILL.md,这里只放代码。

工作流(高一层看):
    1. 验证输入(必填字段 + 类型 + 枚举值)
    2. 尝试首选平台(vercel | aliyun_edge)
    3. 失败 → 走回退链(SKILL.md 失败表第 1 条 + 第 6 条)
    4. 全部失败 → handle_failure 返回降级输出
    5. 成功 → 生成 QR Code,组装最终结果

回退链(由 SKILL.md 「失败处理」表驱动):
    - Vercel 失败(超时/配额)→ 阿里云 Edge
    - 阿里云失败 → 不再回退(避免无限循环),直接降级
    - 环境变量缺失 → 从 config["env_var_overrides"] 补齐
    - 构建错误/客户回滚/防火墙拦截 → 不在 mock 范围,返回降级 + 日志
"""
from __future__ import annotations

import base64
import logging
import time
from typing import Any

from .qrcode import make_qr_png
from .vercel import (
    PLATFORMS,
    DeployError,
    fallback_for,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 异常
# ---------------------------------------------------------------------------

class SkillError(Exception):
    """Skill 失败异常。run() 在输入验证失败或不可恢复错误时抛出。"""


# ---------------------------------------------------------------------------
# 公开接口
# ---------------------------------------------------------------------------

def run(input_data: dict, config: dict | None = None) -> dict:
    """主入口。详见 SKILL.md。

    Args:
        input_data: {repoUrl, branch, framework, targetPlatform, envVars}
        config: 可选,支持以下键:
            - mock_fail_vercel: bool, 强制 vercel 失败(测试用)
            - mock_fail_aliyun: bool, 强制 aliyun 失败(测试用)
            - env_var_overrides: dict, 缺失环境变量时从此补齐

    Returns:
        {previewUrl, qrCode, buildLogs, deployTime}

    Raises:
        SkillError: 输入非法(非 dict / 缺必填字段 / 类型错)
    """
    config = config or {}

    if not validate_input(input_data):
        raise SkillError(f"invalid input: {input_data!r}")

    try:
        return _execute(input_data, config)
    except Exception as exc:  # noqa: BLE001 — 兜底所有,交由 handle_failure 决策
        logger.warning("deploy pipeline failed: %s", exc)
        return handle_failure(exc, input_data, config)


def validate_input(input_data: Any) -> bool:
    """验证输入是否符合 SKILL.md「输入 Schema」。

    规则:
        - 必须是 dict
        - 必填 repoUrl: 非空 str
        - branch/framework: 可选,默认 "main"/"nextjs",必须是 str
        - targetPlatform: 可选,默认 "vercel",必须是 ("vercel","aliyun_edge")
        - envVars: 可选,默认 {},必须是 dict
    """
    if not isinstance(input_data, dict):
        return False

    repo_url = input_data.get("repoUrl")
    if not isinstance(repo_url, str) or not repo_url.strip():
        return False

    branch = input_data.get("branch", "main")
    if not isinstance(branch, str) or not branch:
        return False

    framework = input_data.get("framework", "nextjs")
    if not isinstance(framework, str) or not framework:
        return False

    target = input_data.get("targetPlatform", "vercel")
    if target not in ("vercel", "aliyun_edge"):
        return False

    env_vars = input_data.get("envVars", {})
    if not isinstance(env_vars, dict):
        return False
    # envVars 内部 value 必须是字符串(平台注入限制)
    for k, v in env_vars.items():
        if not isinstance(k, str) or not isinstance(v, str):
            return False

    return True


# ---------------------------------------------------------------------------
# 内部
# ---------------------------------------------------------------------------

def _merge_env(env_vars: dict[str, str], config: dict) -> dict[str, str]:
    """从 config.env_var_overrides 补齐缺失的环境变量(SKILL 失败表第 3 条)。"""
    overrides = config.get("env_var_overrides") or {}
    merged = dict(env_vars or {})
    for k, v in overrides.items():
        merged.setdefault(k, v)
    return merged


def _deploy_once(
    platform: str,
    repo_url: str,
    branch: str,
    framework: str,
    env_vars: dict[str, str],
    config: dict,
) -> tuple[str, list[str]]:
    """调一次平台部署。失败抛 DeployError。"""
    deploy_fn = PLATFORMS[platform]
    return deploy_fn(repo_url, branch, framework, env_vars, config)


def _execute(input_data: dict, config: dict) -> dict:
    """主逻辑:首选 → 回退 → 产出结果。"""
    repo_url = input_data["repoUrl"].strip()
    branch = input_data.get("branch", "main")
    framework = input_data.get("framework", "nextjs")
    target = input_data.get("targetPlatform", "vercel")
    env_vars = _merge_env(input_data.get("envVars", {}), config)

    started = time.time()
    all_logs: list[str] = []
    used_platform = target
    fallback_used = False

    # 第一轮:首选平台
    try:
        preview_url, logs = _deploy_once(
            target, repo_url, branch, framework, env_vars, config
        )
        all_logs.extend(logs)
    except DeployError as exc:
        all_logs.append(f"[core] primary platform '{target}' failed: {exc}")
        # 第二轮:回退平台
        fb = fallback_for(target)
        if fb is None:
            raise
        try:
            preview_url, logs = _deploy_once(
                fb, repo_url, branch, framework, env_vars, config
            )
            all_logs.extend(logs)
            used_platform = fb
            fallback_used = True
            all_logs.append(f"[core] ✓ fallback to '{fb}' succeeded")
        except DeployError as exc2:
            all_logs.append(f"[core] fallback '{fb}' also failed: {exc2}")
            raise

    elapsed = time.time() - started
    deploy_time = f"{elapsed:.1f}s"

    # QR Code:转成 data URI 方便前端直接 <img src=...>
    png_bytes = make_qr_png(preview_url)
    qr_b64 = base64.b64encode(png_bytes).decode("ascii")
    qr_code = f"data:image/png;base64,{qr_b64}"

    if fallback_used:
        all_logs.append(
            f"[core] deployed via fallback: target={target} actual={used_platform}"
        )

    logger.info(
        "deploy ok: target=%s actual=%s url=%s time=%s",
        target, used_platform, preview_url, deploy_time,
    )

    return {
        "previewUrl": preview_url,
        "qrCode": qr_code,
        "buildLogs": "\n".join(all_logs),
        "deployTime": deploy_time,
    }


def handle_failure(error: Exception, input_data: dict, config: dict) -> dict:
    """失败兜底:按 SKILL.md 失败处理表返回降级结果。

    降级约定:
        - previewUrl: 空字符串(前端展示「部署失败,请重试」)
        - qrCode: 空字符串
        - buildLogs: 包含 DEPLOY_FAILED + 异常类型 + 异常消息 + 已尝试的平台
        - deployTime: "0s"
    """
    repo_url = ""
    if isinstance(input_data, dict):
        repo_url = str(input_data.get("repoUrl", ""))

    logs = [
        f"DEPLOY_FAILED: {type(error).__name__}: {error}",
        f"target_repo: {repo_url or '<unknown>'}",
        "action: please retry, or check Vercel/阿里云 dashboard for quota",
    ]
    return {
        "previewUrl": "",
        "qrCode": "",
        "buildLogs": "\n".join(logs),
        "deployTime": "0s",
    }
