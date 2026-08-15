# skill-requirement-interview

> 把客户的口述 / 文字 / 图片 / Figma URL 转化为结构化 PRD —— Manager Agent 的核心 Skill。

---

## 1. 角色

仅 **Manager Agent** 调用。负责：

1. 评估客户描述清晰度（confidence 0-1）
2. `confidence < 0.8` → 生成 3-5 个澄清问题
3. `confidence >= 0.8` → 直接产出 PRD

是 DemoForge 30 分钟流的上游 Skill，PRD 质量决定所有下游 Worker 产出。

---

## 2. 用法

```python
from skills.skill_requirement_interview import run

result = run({
    "rawInput": "我要给销售总监做一个 B 端 SaaS 现场销售演示，玻璃拟态风格，蓝色。",
    "inputType": "text",
    "context": {
        "industry": "B 端 SaaS",
        "scenario": "现场销售演示",
        "urgency": "30 分钟内",
    },
    "previousTurns": [],
})
```

---

## 3. 完整可运行示例

```python
"""
最小可运行示例：信息充足 → 出 PRD；信息模糊 → 反问。
"""
import json
from skills.skill_requirement_interview import run


def show(label: str, payload: dict) -> None:
    print(f"\n=== {label} ===")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


# --- Case 1：信息充足，confidence 高 → 出 PRD ---
rich = {
    "rawInput": (
        "我要给销售总监做一个 B 端 SaaS 现场销售演示的 demo，"
        "目标用户是销售总监和运营，核心走登录到工作台到列表到详情，"
        "希望玻璃拟态风格，蓝色主色调。30 分钟内出。"
    ),
    "inputType": "text",
    "context": {
        "industry": "B 端 SaaS",
        "scenario": "现场销售演示",
        "urgency": "30 分钟内",
    },
    "previousTurns": [
        {"role": "customer", "content": "我们有个 SaaS 想现场给客户演示。"},
        {"role": "manager", "content": "好的，请说一下目标客户。"},
        {"role": "customer", "content": "销售总监和运营，走完整闭环。"},
    ],
}
show("Case 1: rich input → PRD", run(rich))

# --- Case 2：信息模糊，confidence 低 → 反问 ---
vague = {
    "rawInput": "做个好看的",
    "inputType": "text",
    "context": {
        "industry": "C 端",
        "scenario": "现场销售演示",
        "urgency": "30 分钟内",
    },
    "previousTurns": [],
}
show("Case 2: vague input → clarifications", run(vague))
```

运行：

```bash
cd "D:/Google download/claude code/agent infra/demoforge"
python examples/run_skill_requirement_interview.py
```

---

## 4. 输入 Schema

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `rawInput` | `str` | ✅ | 客户口述 / 文字 / 语音转写 / 图片描述 / Figma URL |
| `inputType` | `"text" \| "voice" \| "image" \| "figma_url"` | ✅ | 输入类型，影响 confidence 计算 |
| `context.industry` | `str` | ❌ | B 端 SaaS / C 端 / 工具 / 电商... |
| `context.scenario` | `str` | ❌ | 现场销售演示 / 投资人路演 / 用户调研... |
| `context.urgency` | `str` | ❌ | 30 分钟内 / 24 小时内 / 长期项目 |
| `previousTurns` | `list[{role, content}]` | ❌ | 历史对话；`role ∈ {"customer","manager"}` |

---

## 5. 输出 Schema

```json
{
  "prd": {
    "name": "项目名",
    "pages": [{"name": "登录页", "path": "/login", "keyComponents": ["Input", "Button"]}],
    "userFlows": [{"name": "核心购买流", "steps": ["浏览→加购→结算→支付"]}],
    "style": "glassmorphism | neomorphism | flat | minimalist",
    "colorMood": "blue | purple | green | warm",
    "dataMode": "mock | real_api | static",
    "deployTarget": "vercel | aliyun_edge | self_hosted"
  },
  "clarificationsAsked": ["目标用户是谁？", "要演示几个核心页面？"],
  "confidence": 0.0
}
```

- `confidence < 0.8` 时 `prd = null`、必返回 `clarificationsAsked`
- `confidence >= 0.8` 时 `clarificationsAsked = []`、必返回 `prd`
- 失败时额外带 `degraded: true` + `degradeReason`（不让主流程炸）

---

## 6. 配置（可选 `config` dict）

| 字段 | 默认 | 说明 |
|---|---|---|
| `confidence_threshold` | `0.8` | 反问 / 出 PRD 的分界 |
| `mock_llm` | `True` | 当前实现始终走 mock；接真实 LLM 时改这里 |
| `openai_api_key` | — | 接 OpenAI 时用 |
| `model` | `gpt-4o-mini` | LLM 模型 |

---

## 7. 失败处理（按 SKILL.md 失败处理表）

| 失败场景 | 对策 |
|---|---|
| 客户输入完全模糊（如"做个好看的"） | Manager 主动展示 3-5 个澄清问题 |
| 置信度 < 0.5 | 强制要求客户回答至少 3 个澄清问题 + 启用行业默认 PRD 模板 |
| 语音转写失败 | handle_failure 兜底（fallback 到行业模板） |
| Figma API 鉴权失败 | handle_failure 兜底（提示手动导出 JSON） |
| 客户拒绝回答澄清 | handle_failure 启用降级模式：基于行业默认 PRD 模板 |

实现细节见 [`core.handle_failure`](./core.py)。

---

## 8. Mock LLM

当前实现走 mock（[`prompts.PRD_TEMPLATES`](./prompts.py) + `CLARIFICATION_LIBRARY`），
按 `industry + scenario` 选模板。后续接真实 LLM 时：

1. `core._execute` 改为调 `_call_llm`
2. `_call_llm` 走 `prompts.SYSTEM_PROMPT` + `prompts.USER_PROMPT_TEMPLATE`
3. `config.mock_llm=False` 走 OpenAI SDK

prompt 模板已就位，零成本切换。

---

## 9. 测试

```bash
cd "D:/Google download/claude code/agent infra/demoforge"
python -m pytest skills/skill-requirement-interview/test_core.py -v
```

13 个测试覆盖：
- 正常路径（高 / 低 confidence）
- 校验失败（缺字段、类型错、role 错）
- 失败处理（降级输出）
- Mock LLM 模板正确性
- 多轮对话对 confidence 的影响
- 阈值覆盖

---

## 10. 限制

- **Mock LLM**：当前是模板，PRD 内容是预设；接真实 LLM 后才能根据客户原话生成定制 PRD
- **Figma URL**：`inputType=figma_url` 仅影响 confidence（+0.1），不真去拉 Figma API
- **图片 / 语音**：同样仅影响 confidence，不做多模态解析
- **行业模板**：覆盖 B 端 SaaS / C 端 / 电商 / 工具；其他 industry fallback 到 `_default`

---

## 11. 复用价值

- 可下沉为独立 SDK，发布到 PyPI
- 可适配更多领域（教育 / 医疗 / 金融）的 PRD 模板
- 配合真实 LLM 后，可作为通用 "需求访谈" 引擎

---

> DemoForge · Mavis 协作出品 · Apache 2.0
