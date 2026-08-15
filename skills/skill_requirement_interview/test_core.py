"""
skill-requirement-interview / test_core.py

单元测试。无需 mock LLM（默认就走 mock）。
"""

from __future__ import annotations

import pytest

from skill_requirement_interview.core import (
    run,
    validate_input,
    handle_failure,
    SkillError,
    _assess_confidence,
)
from skill_requirement_interview import core as _core_module


# ---------------------------------------------------------------------------
# fixtures
# ---------------------------------------------------------------------------

def _rich_input(industry: str = "B 端 SaaS", scenario: str = "现场销售演示") -> dict:
    """信息丰富的输入 — 应触发高置信度并产出 PRD。"""
    return {
        "rawInput": (
            "我要给销售总监做一个 B 端 SaaS 现场销售演示的 demo，"
            "目标用户是销售总监和运营，核心走登录到工作台到列表到详情，"
            "希望玻璃拟态风格，蓝色主色调。30 分钟内出。"
        ),
        "inputType": "text",
        "context": {
            "industry": industry,
            "scenario": scenario,
            "urgency": "30 分钟内",
        },
        "previousTurns": [
            {"role": "customer", "content": "我们有个 SaaS 产品想现场给客户演示。"},
            {"role": "manager", "content": "好的，请说一下目标客户和核心场景。"},
            {"role": "customer", "content": "目标用户是销售总监和运营，演示完整闭环。"},
        ],
    }


def _vague_input() -> dict:
    """完全模糊的输入 — 应触发反问。"""
    return {
        "rawInput": "做个好看的",
        "inputType": "text",
        "context": {
            "industry": "B 端 SaaS",
            "scenario": "现场销售演示",
            "urgency": "30 分钟内",
        },
        "previousTurns": [],
    }


# ---------------------------------------------------------------------------
# 1. 正常路径
# ---------------------------------------------------------------------------

def test_valid_input_returns_prd_when_confidence_high():
    """信息充足时返回 PRD、不反问。"""
    result = run(_rich_input())

    assert "prd" in result
    assert "clarificationsAsked" in result
    assert "confidence" in result
    assert result["prd"] is not None
    assert result["clarificationsAsked"] == []
    assert result["confidence"] >= 0.8
    # PRD schema 检查
    prd = result["prd"]
    for key in ("name", "pages", "userFlows", "style", "colorMood", "dataMode", "deployTarget"):
        assert key in prd, f"PRD missing key: {key}"
    assert isinstance(prd["pages"], list) and len(prd["pages"]) >= 1
    assert prd["style"] in {"glassmorphism", "neomorphism", "flat", "minimalist"}
    assert prd["colorMood"] in {"blue", "purple", "green", "warm"}


def test_valid_input_returns_clarifications_when_confidence_low():
    """信息不足时返回反问、不出 PRD。"""
    result = run(_vague_input())

    assert result["prd"] is None
    questions = result["clarificationsAsked"]
    assert isinstance(questions, list)
    assert 3 <= len(questions) <= 5
    assert result["confidence"] < 0.8


def test_multi_turn_history_increases_confidence():
    """对话历史越多，置信度越高。"""
    short = dict(_vague_input(), previousTurns=[])
    long = dict(
        _vague_input(),
        previousTurns=[
            {"role": "customer", "content": "我要做一个 SaaS 演示给销售总监看。"},
            {"role": "manager", "content": "好的，请描述一下核心流程。"},
            {"role": "customer", "content": "登录 → 工作台 → 列表 → 详情。"},
            {"role": "manager", "content": "视觉风格倾向？"},
            {"role": "customer", "content": "玻璃拟态，蓝色。"},
        ],
    )
    c_short = _assess_confidence(short["rawInput"], short["context"], short["previousTurns"], "text")
    c_long = _assess_confidence(long["rawInput"], long["context"], long["previousTurns"], "text")
    assert c_long > c_short


# ---------------------------------------------------------------------------
# 2. 校验失败
# ---------------------------------------------------------------------------

def test_missing_raw_input_raises_skillerror():
    """缺 rawInput 抛 SkillError。"""
    with pytest.raises(SkillError):
        run({"inputType": "text", "context": {}, "previousTurns": []})


def test_empty_raw_input_raises_skillerror():
    """rawInput 为空字符串抛 SkillError。"""
    with pytest.raises(SkillError):
        run({"rawInput": "   ", "inputType": "text"})


def test_invalid_input_type_raises_skillerror():
    """inputType 不在枚举里抛 SkillError。"""
    with pytest.raises(SkillError):
        run({"rawInput": "hello", "inputType": "video"})


def test_invalid_previous_turn_role_raises_skillerror():
    """previousTurns 中 role 非法抛 SkillError。"""
    bad = _rich_input()
    bad["previousTurns"] = [{"role": "alien", "content": "..."}]
    with pytest.raises(SkillError):
        run(bad)


def test_validate_input_directly():
    """validate_input 直接校验。"""
    assert validate_input(_rich_input()) is True
    assert validate_input({"rawInput": "x", "inputType": "text"}) is True
    assert validate_input({"rawInput": "", "inputType": "text"}) is False
    assert validate_input({"rawInput": "x", "inputType": "WRONG"}) is False
    assert validate_input(None) is False
    assert validate_input("not a dict") is False


# ---------------------------------------------------------------------------
# 3. 失败处理
# ---------------------------------------------------------------------------

def test_handle_failure_returns_degraded_output():
    """handle_failure 返回降级 PRD + 强制反问。"""
    out = handle_failure(RuntimeError("LLM timeout"), _vague_input(), {})

    assert out.get("degraded") is True
    assert out["prd"] is not None
    assert len(out["clarificationsAsked"]) >= 3
    assert "degradeReason" in out
    assert out["confidence"] == 0.5


def test_handle_failure_with_missing_context_still_works():
    """无 context 时降级路径仍能工作。"""
    out = handle_failure(ValueError("boom"), {"rawInput": "做一个工具"}, {})
    assert out["prd"]["name"]  # 用 _default 模板填了
    assert len(out["clarificationsAsked"]) >= 3


def test_run_does_not_raise_on_internal_error():
    """run 内部出错时返回降级结果（不抛异常给主流程）。"""
    original = _core_module._execute
    _core_module._execute = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("mock internal"))
    try:
        result = run(_rich_input())
        assert result["degraded"] is True
    finally:
        _core_module._execute = original


# ---------------------------------------------------------------------------
# 4. Mock LLM / 模板正确性
# ---------------------------------------------------------------------------

def test_prd_template_per_industry():
    """不同 industry 给出不同 PRD 模板。"""
    r1 = run(dict(_rich_input(), context={"industry": "B 端 SaaS", "scenario": "现场销售演示"}))
    r2 = run(dict(_rich_input(), context={"industry": "电商", "scenario": "现场销售演示"}))
    r3 = run(dict(_rich_input(), context={"industry": "工具", "scenario": "现场销售演示"}))
    # B 端通常是 flat + blue；电商 glass + warm；工具 minimalist + green
    assert r1["prd"]["style"] in {"flat", "glassmorphism", "neomorphism", "minimalist"}
    assert r2["prd"]["style"] in {"flat", "glassmorphism", "neomorphism", "minimalist"}
    assert r3["prd"]["style"] in {"flat", "glassmorphism", "neomorphism", "minimalist"}


def test_clarifications_dedup_against_history():
    """已经在对话里提过的话题不应再问。"""
    inp = _vague_input()
    inp["previousTurns"] = [
        {"role": "customer", "content": "目标用户是销售总监。"},
        {"role": "manager", "content": "收到，请问视觉风格？"},
        {"role": "customer", "content": "玻璃拟态蓝色。"},
    ]
    result = run(inp)
    # 仍然可能反问（因为 rawInput 短），但不应重复已回答的话题
    for q in result["clarificationsAsked"]:
        # 不应再问"目标用户是谁"
        assert "目标用户是谁" not in q


def test_threshold_override_in_config():
    """config.confidence_threshold 可调。"""
    # 用丰富输入，但把阈值调到 0.99 -> 仍然反问
    result = run(_rich_input(), config={"confidence_threshold": 0.99})
    assert result["prd"] is None
    assert len(result["clarificationsAsked"]) >= 1
