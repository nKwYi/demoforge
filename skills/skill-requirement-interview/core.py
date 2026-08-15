"""
skill-requirement-interview / core.py

主逻辑：把客户的口述 / 文字 / 图片 / Figma URL 转化为结构化 PRD。
- 评估置信度
- < 0.8 生成 3-5 个澄清问题
- >= 0.8 直接产出 PRD
- LLM 调用用 mock（按 industry + scenario 选模板）
"""

from __future__ import annotations

import logging
import re
from typing import Any

from . import prompts as P

logger = logging.getLogger(__name__)

# 置信度阈值（可在 config 中覆盖）
DEFAULT_CONFIDENCE_THRESHOLD = 0.8
MIN_CLARIFICATIONS = 3
MAX_CLARIFICATIONS = 5


class SkillError(Exception):
    """Skill 失败异常"""
    pass


# ---------------------------------------------------------------------------
# 1. 主入口
# ---------------------------------------------------------------------------

def run(input_data: dict, config: dict | None = None) -> dict:
    """Skill 主入口。

    Args:
        input_data: 符合 SKILL.md 输入 Schema 的 dict
        config: 可选配置；支持 ``confidence_threshold`` / ``mock_llm``

    Returns:
        符合 SKILL.md 输出 Schema 的 dict

    Raises:
        SkillError: 输入验证失败时
    """
    config = config or {}

    if not validate_input(input_data):
        raise SkillError(f"Invalid input: {input_data}")

    try:
        result = _execute(input_data, config)
    except Exception as exc:
        logger.exception("skill-requirement-interview execution failed")
        return handle_failure(exc, input_data, config)

    return result


# ---------------------------------------------------------------------------
# 2. 输入验证
# ---------------------------------------------------------------------------

_VALID_INPUT_TYPES = {"text", "voice", "image", "figma_url"}


def validate_input(input_data: dict) -> bool:
    """验证输入是否符合 Schema。"""
    if not isinstance(input_data, dict):
        return False

    raw = input_data.get("rawInput")
    if not isinstance(raw, str) or not raw.strip():
        return False

    input_type = input_data.get("inputType")
    if input_type not in _VALID_INPUT_TYPES:
        return False

    context = input_data.get("context")
    if context is not None and not isinstance(context, dict):
        return False

    prev_turns = input_data.get("previousTurns")
    if prev_turns is not None:
        if not isinstance(prev_turns, list):
            return False
        for turn in prev_turns:
            if not isinstance(turn, dict):
                return False
            if turn.get("role") not in {"customer", "manager"}:
                return False
            if not isinstance(turn.get("content", ""), str):
                return False

    return True


# ---------------------------------------------------------------------------
# 3. 主逻辑
# ---------------------------------------------------------------------------

def _execute(input_data: dict, config: dict) -> dict:
    """执行主逻辑：评估置信度 -> 反问 / 出 PRD。"""
    raw_input: str = input_data["rawInput"].strip()
    context: dict = input_data.get("context") or {}
    prev_turns: list = input_data.get("previousTurns") or []
    input_type: str = input_data["inputType"]

    confidence = _assess_confidence(raw_input, context, prev_turns, input_type)
    threshold = float(config.get("confidence_threshold", DEFAULT_CONFIDENCE_THRESHOLD))

    logger.info(
        "confidence=%.2f threshold=%.2f industry=%s scenario=%s",
        confidence, threshold, context.get("industry"), context.get("scenario"),
    )

    if confidence < threshold:
        questions = _generate_clarifications(raw_input, context, prev_turns)
        return {
            "prd": None,
            "clarificationsAsked": questions,
            "confidence": round(confidence, 2),
        }

    prd = _build_prd(raw_input, context, prev_turns)
    return {
        "prd": prd,
        "clarificationsAsked": [],
        "confidence": round(confidence, 2),
    }


def _assess_confidence(
    raw_input: str, context: dict, prev_turns: list, input_type: str
) -> float:
    """评估客户描述清晰度，返回 0-1 的置信度。

    评估维度（每项 0-1，加权求和）：
    - 内容长度与具体度（35%）
    - 关键信息完整度（行业 / 用户 / 页面 / 风格）(35%)
    - 对话历史（多轮补充）(20%)
    - 输入类型清晰度（10%）
    """
    score = 0.0

    # 维度 1：内容长度与具体度
    length = len(raw_input)
    if length < 5:
        length_score = 0.05
    elif length < 20:
        length_score = 0.3
    elif length < 60:
        length_score = 0.6
    elif length < 150:
        length_score = 0.8
    else:
        length_score = 0.95
    score += length_score * 0.35

    # 维度 2：关键信息完整度（正则匹配核心关键词）
    keywords = {
        "industry": r"(B ?端|企业|SaaS|C ?端|电商|工具|教育|医疗|金融|社交|游戏|内容|餐饮|出行)",
        "user": r"(用户|客户|老板|用户群|人群|受众|目标|面向|给谁|给.*用)",
        "page": r"(页面|页|界面|首页|详情|列表|登录|注册|个人中心|管理台|工作台|看板)",
        "style": r"(风格|玻璃|拟物|极简|扁平|毛玻璃|glassmorphism|neomorphism|flat|minimalist|渐变|插画|卡通|商务|科技感)",
    }
    hits = sum(1 for pat in keywords.values() if re.search(pat, raw_input, re.IGNORECASE))
    keyword_score = hits / len(keywords)
    score += keyword_score * 0.35

    # 维度 3：对话历史
    customer_turns = sum(1 for t in prev_turns if t.get("role") == "customer")
    history_score = min(customer_turns / 3.0, 1.0)
    score += history_score * 0.20

    # 维度 4：输入类型清晰度
    type_score = {
        "text": 0.9,
        "voice": 0.7,  # 语音转写可能有误差
        "image": 0.8,  # 多模态能补充信息但仍有歧义
        "figma_url": 1.0,  # 有设计稿最清晰
    }.get(input_type, 0.5)
    score += type_score * 0.10

    return max(0.0, min(score, 1.0))


def _generate_clarifications(
    raw_input: str, context: dict, prev_turns: list
) -> list[str]:
    """生成 3-5 个澄清问题。"""
    industry = (context or {}).get("industry", "")
    scenario = (context or {}).get("scenario", "")

    asked = _extract_asked_topics(raw_input, prev_turns)
    pool = P.CLARIFICATION_LIBRARY.get(industry, P.CLARIFICATION_LIBRARY["_default"])
    scenario_pool = pool.get(scenario, [])

    questions: list[str] = []
    for q in scenario_pool + pool["_default"]:
        topic = _topic_of_question(q)
        if topic in asked:
            continue
        if q not in questions:
            questions.append(q)
        if len(questions) >= MAX_CLARIFICATIONS:
            break

    # 不足则补默认问题
    for q in P.FALLBACK_QUESTIONS:
        if len(questions) >= MAX_CLARIFICATIONS:
            break
        if q not in questions:
            questions.append(q)

    return questions[:MAX_CLARIFICATIONS] or P.FALLBACK_QUESTIONS[:MIN_CLARIFICATIONS]


def _extract_asked_topics(raw_input: str, prev_turns: list) -> set[str]:
    """从 raw_input 与对话历史里识别已覆盖的话题。"""
    text = raw_input + "\n" + "\n".join(
        t.get("content", "") for t in prev_turns if t.get("role") == "customer"
    )
    topic_patterns = {
        "user": r"(用户|客户|老板|人群|受众|目标|面向|给谁)",
        "page": r"(页面|界面|几页|几个页面|哪些页)",
        "style": r"(风格|玻璃|拟物|极简|扁平|色调|颜色|视觉)",
        "data": r"(数据|接口|API|真实|假数据|模拟数据|mock)",
        "deploy": r"(部署|上线|托管|vercel|阿里云|自建)",
        "flow": r"(流程|路径|核心流程|用户旅程|操作步骤)",
        "urgency": r"(多久|什么时候|deadline|截止|紧急|加急)",
    }
    return {topic for topic, pat in topic_patterns.items() if re.search(pat, text, re.IGNORECASE)}


def _topic_of_question(question: str) -> str:
    """根据问题文本粗略识别话题。"""
    if "用户" in question or "谁" in question:
        return "user"
    if "页面" in question:
        return "page"
    if "风格" in question or "视觉" in question or "颜色" in question:
        return "style"
    if "数据" in question or "接口" in question:
        return "data"
    if "部署" in question or "上线" in question:
        return "deploy"
    if "流程" in question:
        return "flow"
    if "时间" in question or "多久" in question:
        return "urgency"
    return "_other"


def _build_prd(raw_input: str, context: dict, prev_turns: list) -> dict:
    """从 mock LLM 取出 PRD 模板。"""
    industry = (context or {}).get("industry", "_default")
    scenario = (context or {}).get("scenario", "_default")

    template = P.PRD_TEMPLATES.get(industry, P.PRD_TEMPLATES["_default"])
    prd = _deep_copy_dict(template)

    # 项目名：用 raw_input 前 16 个非空字符
    prd["name"] = _extract_project_name(raw_input)

    # dataMode / deployTarget 按 scenario 微调
    if scenario.startswith("现场销售") or scenario.startswith("投资人"):
        prd["dataMode"] = "mock"
        prd["deployTarget"] = "vercel"
    elif scenario.startswith("用户调研"):
        prd["dataMode"] = "real_api"
        prd["deployTarget"] = "self_hosted"
    elif "加急" in scenario or "30" in scenario:
        prd["deployTarget"] = "vercel"

    return prd


def _extract_project_name(raw_input: str) -> str:
    """从客户描述里抽项目名。"""
    # 优先匹配 "做一个XX系统/平台/网站/App"
    m = re.search(r"(做一个|开发一个|需要个?|要个?)\s*([\u4e00-\u9fa5A-Za-z0-9·\.\- ]{2,16}?)(系统|平台|网站|App|应用|小程序|H5|页面)?", raw_input)
    if m:
        return m.group(0).strip()
    # 否则取前 12 字符
    return raw_input[:12].strip() or "未命名项目"


def _deep_copy_dict(d: dict) -> dict:
    """浅深复制（PRD 全是 dict/list/str，安全）。"""
    import copy
    return copy.deepcopy(d)


# ---------------------------------------------------------------------------
# 4. 失败处理（按 SKILL.md 失败处理表）
# ---------------------------------------------------------------------------

def handle_failure(error: Exception, input_data: dict, config: dict) -> dict:
    """失败处理。返回降级输出，而非抛异常（保持主流程不断）。

    对策（按 SKILL.md 失败处理表）：
    - 客户输入完全模糊：返回 3 个 demo 风格 + 高 confidence 反问
    - 置信度 < 0.5：强制要求至少 3 个澄清问题
    - 语音转写失败：fallback 到 text
    - Figma API 鉴权失败：提示手动导出
    - 客户拒绝回答：启用行业默认 PRD 模板
    """
    logger.warning("handling failure: %s", error)

    raw_input = (input_data or {}).get("rawInput", "")
    context = (input_data or {}).get("context") or {}
    industry = context.get("industry", "_default")

    # 默认：按行业取兜底 PRD
    fallback_prd = _deep_copy_dict(P.PRD_TEMPLATES.get(industry, P.PRD_TEMPLATES["_default"]))
    fallback_prd["name"] = _extract_project_name(raw_input) or "未命名项目"

    # 强制反问
    forced_questions = P.FALLBACK_QUESTIONS[:MIN_CLARIFICATIONS]

    return {
        "prd": fallback_prd,
        "clarificationsAsked": forced_questions,
        "confidence": 0.5,
        "degraded": True,
        "degradeReason": str(error),
    }
