---
name: skill-requirement-interview
description: Turn client verbal briefs, text, images, and Figma URLs into a structured PRD with confidence scoring and clarifying questions.
metadata:
  version: "1.0.0"
  maturity: demo
---

# skill-requirement-interview

> Manager Agent 的核心 Skill。把客户的模糊描述转化为结构化 PRD。

---

## 1. 名称与定位

- **名称**：`skill-requirement-interview`
- **定位**：Manager Agent 的核心 Skill，把客户的口述 / 文字 / 图片 / Figma URL 转化为结构化 PRD
- **核心价值**：让 AI 像资深 PM 一样主动反问，而不是被动等待
- **Agent 归属**：Manager（**仅** Manager 直接调用）

---

## 2. 输入 Schema

```json
{
  "rawInput": "客户口述的文字/语音转写/图片描述",
  "inputType": "text | voice | image | figma_url",
  "context": {
    "industry": "B 端 SaaS / C 端 / 工具 / 电商...",
    "scenario": "现场销售演示 / 投资人路演 / 用户调研...",
    "urgency": "30 分钟内 / 24 小时内 / 长期项目"
  },
  "previousTurns": [
    {"role": "customer", "content": "..."},
    {"role": "manager", "content": "..."}
  ]
}
```

---

## 3. 输出 Schema

```json
{
  "prd": {
    "name": "项目名",
    "pages": [
      {"name": "登录页", "path": "/login", "keyComponents": ["Input", "Button"]}
    ],
    "userFlows": [
      {"name": "核心购买流", "steps": ["浏览→加购→结算→支付"]}
    ],
    "style": "glassmorphism | neomorphism | flat | minimalist",
    "colorMood": "blue | purple | green | warm",
    "dataMode": "mock | real_api | static",
    "deployTarget": "vercel | aliyun_edge | self_hosted"
  },
  "clarificationsAsked": ["目标用户是谁？", "要演示几个核心页面？"],
  "confidence": 0.0
}
```

---

## 4. 调用条件

- **触发时机**：每次 Manager 收到客户输入时
- **前置条件**：客户已发送第一条消息
- **后续动作**：
  - 如 `confidence < 0.8`：自动触发反问
  - 如 `confidence ≥ 0.8`：直接输出 PRD 给 Manager

---

## 5. 依赖工具

| 工具 | 是否必需 | 用途 |
|---|---|---|
| LLM 推理 | **必需** | 理解客户意图 + 生成澄清问题（推荐 Qwen-Plus / GPT-4o-mini） |
| 语音转文字 | 条件性 | 仅 `inputType=voice` 时 |
| 多模态图像理解 | 条件性 | 仅 `inputType=image` 时 |
| Figma API | 条件性 | 仅 `inputType=figma_url` 时 |

---

## 6. 失败处理

| 失败场景 | 对策 |
|---|---|
| 客户输入完全模糊（如"做个好看的"） | Manager 主动展示 3 个 demo 风格示例让客户选 |
| LLM 推理置信度 < 0.5 | 强制要求客户回答至少 3 个澄清问题 |
| 语音转写失败 | 回退到文字输入模式 |
| Figma API 鉴权失败 | 提示客户手动导出 JSON |
| 客户拒绝回答澄清 | 启用降级模式：基于行业默认 PRD 模板 |

---

## 7. 复用价值

**跨场景复用**：
- 可用于任何"需求访谈"类 Agent（不只是 demo 生成）
- 可下沉为独立 SDK，被其他项目调用
- 可适配不同领域（电商 / SaaS / 工具 / 教育）的 PRD 模板

**独立开源潜力**：**极高**。可以单独发布到 npm / pypi，被任何 AI 应用调用。

**典型复用场景**：
- AI 产品经理助手
- AI 售前需求收集
- AI 投资人项目摘要
- AI 客户成功回访记录

---

## 8. 与多 Agent 协同关系

- **调用方**：仅 Manager Agent
- **不直接被 Worker 调用**：Worker 通过消费 Manager 的 PRD 输出工作
- **间接影响**：PRD 质量决定所有下游 Worker 的产出质量
- **架构地位**：**上游 Skill**，决定整个 30 分钟流的起点质量

---

## 9. 实现要点（推荐）

```python
# 伪代码
def interview(raw_input, context, previous_turns):
    confidence = assess_confidence(raw_input, context)
    if confidence < 0.8:
        questions = generate_clarifications(raw_input, context)
        return {"action": "ask", "questions": questions, "confidence": confidence}
    else:
        prd = extract_prd(raw_input, context, previous_turns)
        return {"action": "produce", "prd": prd, "confidence": confidence}
```

**关键设计**：
- 置信度阈值（推荐 0.8）可调
- 反问问题库预设（按行业 / 场景分类）
- PRD 模板按 style + dataMode + deployTarget 维度组合

---

> 由 DemoForge Agent 团队定义 · Apache 2.0
