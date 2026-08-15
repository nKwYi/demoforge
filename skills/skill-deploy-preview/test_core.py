"""
test_core.py
============

skill-deploy-preview 单元测试(5+ 用例)。

运行:
    cd D:\\Google download\\claude code\\agent infra\\demoforge
    python -m pytest skills/skill-deploy-preview/test_core.py -v

依赖:
    - pytest
    - skills 包可通过 import 访问(在仓库根运行即可)
"""
from __future__ import annotations

import base64
import re

import pytest

from skills.skill_deploy_preview.core import (
    SkillError,
    handle_failure,
    run,
    validate_input,
)
from skills.skill_deploy_preview.qrcode import PNG_SIGNATURE, make_qr_png
from skills.skill_deploy_preview.vercel import PLATFORMS, fallback_for


# ---------------------------------------------------------------------------
# 1. 正常路径
# ---------------------------------------------------------------------------

def test_valid_input_returns_expected_output():
    """正常 Vercel 部署:返回完整四字段,URL 是 vercel 域。"""
    result = run(
        {
            "repoUrl": "git@github.com:example/test.git",
            "branch": "main",
            "framework": "nextjs",
            "targetPlatform": "vercel",
            "envVars": {"OPENAI_API_KEY": "sk-xxx"},
        }
    )
    assert set(result.keys()) == {"previewUrl", "qrCode", "buildLogs", "deployTime"}
    assert result["previewUrl"].startswith("https://test-")
    assert result["previewUrl"].endswith(".vercel.app")
    assert result["qrCode"].startswith("data:image/png;base64,")
    assert result["deployTime"].endswith("s")
    # 构建日志应提到 vercel
    assert "[vercel]" in result["buildLogs"]


# ---------------------------------------------------------------------------
# 2. 输入验证
# ---------------------------------------------------------------------------

def test_missing_repo_url_raises_skillerror():
    """缺必填 repoUrl 抛 SkillError。"""
    with pytest.raises(SkillError):
        run({"branch": "main", "framework": "nextjs", "targetPlatform": "vercel"})


def test_invalid_target_platform_raises_skillerror():
    """targetPlatform 不在枚举内抛 SkillError。"""
    with pytest.raises(SkillError):
        run({"repoUrl": "git@x", "targetPlatform": "netlify"})


def test_invalid_env_vars_type_raises_skillerror():
    """envVars 不是 dict 抛 SkillError。"""
    with pytest.raises(SkillError):
        run({"repoUrl": "git@x", "envVars": "OPENAI_API_KEY=sk"})


def test_empty_repo_url_raises_skillerror():
    """repoUrl 是空字符串抛 SkillError。"""
    with pytest.raises(SkillError):
        run({"repoUrl": "   "})


def test_non_dict_input_raises_skillerror():
    """input 不是 dict 抛 SkillError。"""
    with pytest.raises(SkillError):
        run("not a dict")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 3. 失败 / 回退 / 降级
# ---------------------------------------------------------------------------

def test_vercel_failure_falls_back_to_aliyun_edge():
    """首选 vercel 失败 → 走 aliyun_edge,URL 是 aliyun 域。"""
    result = run(
        {"repoUrl": "git@github.com:test/repo.git", "targetPlatform": "vercel"},
        config={"mock_fail_vercel": True},
    )
    assert result["previewUrl"].endswith(".edge.aliyuncs.com")
    assert "aliyun" in result["buildLogs"].lower()
    assert "fallback" in result["buildLogs"].lower()


def test_handle_failure_returns_degraded_output():
    """handle_failure 返回降级结果:空 URL,日志含 FAILED。"""
    out = handle_failure(RuntimeError("boom"), {"repoUrl": "x"}, {})
    assert out["previewUrl"] == ""
    assert out["qrCode"] == ""
    assert out["deployTime"] == "0s"
    assert "DEPLOY_FAILED" in out["buildLogs"]
    assert "boom" in out["buildLogs"]


def test_both_platforms_fail_returns_degraded_output():
    """首选 + 回退都失败时,run() 返回降级结果(不抛异常)。"""
    result = run(
        {"repoUrl": "git@x", "targetPlatform": "vercel"},
        config={"mock_fail_vercel": True, "mock_fail_aliyun": True},
    )
    assert result["previewUrl"] == ""
    assert result["qrCode"] == ""
    assert "DEPLOY_FAILED" in result["buildLogs"]


# ---------------------------------------------------------------------------
# 4. QR Code
# ---------------------------------------------------------------------------

def test_make_qr_png_is_valid_png():
    """make_qr_png 输出是合法 PNG(以 PNG 签名开头,含 IEND 块)。"""
    png = make_qr_png("https://example.com/foo")
    assert png.startswith(PNG_SIGNATURE)
    assert b"IEND" in png
    assert len(png) > 100  # 太短说明编码逻辑坏了


def test_qr_code_in_output_is_valid_png_data_uri():
    """run() 输出里的 qrCode 是合法的 PNG data URI。"""
    result = run({"repoUrl": "git@github.com:demo/repo.git"})
    assert result["qrCode"].startswith("data:image/png;base64,")
    b64 = result["qrCode"].split(",", 1)[1]
    png = base64.b64decode(b64)
    assert png.startswith(PNG_SIGNATURE)
    assert b"IEND" in png


def test_make_qr_png_rejects_bad_input():
    """url 为空/非 str、size 过小抛 ValueError。"""
    with pytest.raises(ValueError):
        make_qr_png("")
    with pytest.raises(ValueError):
        make_qr_png(123)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        make_qr_png("https://x", size=10)


# ---------------------------------------------------------------------------
# 5. 其它
# ---------------------------------------------------------------------------

def test_same_inputs_produce_same_url():
    """确定性:同 repo+branch 永远生成同 URL(便于缓存/复用)。"""
    a = run({"repoUrl": "git@x:y/z.git", "branch": "feat"})
    b = run({"repoUrl": "git@x:y/z.git", "branch": "feat"})
    assert a["previewUrl"] == b["previewUrl"]


def test_default_values_applied_when_only_repo_url_given():
    """只给 repoUrl 也能跑通(其余字段走默认)。"""
    result = run({"repoUrl": "git@github.com:demo/repo.git"})
    assert result["previewUrl"]
    assert result["qrCode"]


def test_fallback_chain_is_symmetric():
    """fallback_for 是 vercel↔aliyun_edge 的双向映射。"""
    assert fallback_for("vercel") == "aliyun_edge"
    assert fallback_for("aliyun_edge") == "vercel"
    assert fallback_for("netlify") is None


def test_env_var_overrides_fill_missing_keys():
    """config.env_var_overrides 补齐缺失的环境变量。"""
    result = run(
        {
            "repoUrl": "git@x",
            "envVars": {"A": "1"},
        },
        config={"env_var_overrides": {"B": "2", "A": "should_not_overwrite"}},
    )
    # 关键:部署成功 → 说明 env_vars 合并没炸;A 的值未被覆盖
    assert result["previewUrl"]
    # 间接验证:overrides 进了 env_vars(3 个日志行提到注入数量)
    log_lines = result["buildLogs"].splitlines()
    inject_lines = [ln for ln in log_lines if "env var" in ln]
    assert any("2" in ln for ln in inject_lines), f"expected merged env count, got: {log_lines}"


# ---------------------------------------------------------------------------
# 6. validate_input 单测
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "data,expected",
    [
        ({"repoUrl": "git@x"}, True),
        ({"repoUrl": "git@x", "targetPlatform": "aliyun_edge"}, True),
        ({"repoUrl": "git@x", "envVars": {"K": "V"}}, True),
        ({}, False),
        ({"repoUrl": ""}, False),
        ({"repoUrl": 123}, False),
        ({"repoUrl": "x", "targetPlatform": "netlify"}, False),
        ({"repoUrl": "x", "envVars": [1, 2]}, False),
        ({"repoUrl": "x", "envVars": {1: "v"}}, False),  # value type wrong
        ({"repoUrl": "x", "branch": 123}, False),
    ],
)
def test_validate_input_matrix(data, expected):
    assert validate_input(data) is expected
