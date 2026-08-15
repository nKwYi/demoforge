"""
skill-requirement-interview / prompts.py

LLM prompt 模板 + Mock 数据（澄清问题库 / PRD 模板）。

注：当前实现走 mock LLM，不真发请求。这里集中存"按行业 / 场景分类"的预设，
方便后续接真实 LLM 时复用。
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# 1. 真实 LLM 用的 system / user prompt（保留供将来升级）
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """你是 Manager Agent 的需求访谈助手。
你像一位资深 PM，需要把客户的模糊描述转化为结构化 PRD。
当信息不足时，**主动反问** 3-5 个关键问题；
当信息足够时，**直接产出 PRD**。

输入：客户原始描述 + 行业 + 场景 + 紧急度 + 历史对话
输出（JSON）：
{
  "action": "ask" | "produce",
  "confidence": 0.0-1.0,
  "questions": ["..."],         // 仅 action=ask
  "prd": { ... PRD schema ... } // 仅 action=produce
}
"""

USER_PROMPT_TEMPLATE = """行业：{industry}
场景：{scenario}
紧急度：{urgency}
输入类型：{input_type}
对话历史：{prev_turns}

客户原始描述：
\"\"\"{raw_input}\"\"\"

请判断：
1. 你的置信度（0-1）
2. 若 < 0.8：返回 3-5 个澄清问题
3. 若 >= 0.8：返回完整 PRD
"""


# ---------------------------------------------------------------------------
# 2. 澄清问题库（按 industry -> scenario 分类）
# ---------------------------------------------------------------------------

CLARIFICATION_LIBRARY: dict[str, dict[str, list[str]]] = {
    "B 端 SaaS": {
        "现场销售演示": [
            "目标客户的角色是？（销售总监 / 运营 / IT 决策人）",
            "演示最关键的 1 个核心场景是？",
            "希望走完整闭环，还是只演示关键页面？",
            "需要现场可改数据让客户体验，还是固定 demo 数据？",
            "部署环境是客户内网还是公网？",
        ],
        "投资人路演": [
            "这次路演希望重点展示的核心能力是？",
            "3-5 分钟演讲里要讲清楚哪几个差异化点？",
            "目标投资人画像？（早期 VC / 战略投资 / CVC）",
            "现场是否需要 Q&A 互动环节？",
        ],
        "_default": [
            "目标用户的角色与规模是？",
            "现有系统/竞品是什么？",
            "需要对接哪些外部 API？",
        ],
    },
    "C 端": {
        "现场销售演示": [
            "核心目标用户画像是？（年龄段 / 场景）",
            "希望走通的关键路径是？",
            "首屏要传达的卖点一句话是？",
            "需要现场改样式让客户选风格吗？",
        ],
        "用户调研": [
            "调研目标：可用性 / 偏好 / 转化率？",
            "目标用户分层是？",
            "调研样本量与渠道？",
            "要收集哪些行为数据？",
        ],
        "_default": [
            "目标用户是谁？",
            "解决什么痛点？",
            "有哪些核心页面？",
        ],
    },
    "电商": {
        "现场销售演示": [
            "商品类目是？（服饰 / 3C / 美妆 / 综合）",
            "演示完整购买闭环还是仅展示商品详情？",
            "需要现场切换 SKU 让客户体验吗？",
            "支付环节是否要演示？",
        ],
        "_default": [
            "商品类目和客单价？",
            "核心转化路径？",
            "需要演示支付流程吗？",
        ],
    },
    "工具": {
        "_default": [
            "核心用户的角色是？",
            "工具要解决哪个具体痛点？",
            "输入输出数据是什么？",
            "是否需要导出/分享功能？",
        ],
    },
    "_default": {
        "_default": [
            "目标用户是谁？",
            "要演示几个核心页面？",
            "希望什么视觉风格？（玻璃 / 极简 / 扁平）",
        ],
    },
}


FALLBACK_QUESTIONS: list[str] = [
    "目标用户是谁？",
    "要演示哪几个核心页面？",
    "希望什么视觉风格？",
    "数据来源：mock / 真实 API / 静态？",
    "部署目标：Vercel / 阿里云边缘 / 自建？",
]


# ---------------------------------------------------------------------------
# 3. PRD 模板（按 industry 分类）
# ---------------------------------------------------------------------------

PRD_TEMPLATES: dict[str, dict] = {
    "B 端 SaaS": {
        "name": "未命名项目",
        "pages": [
            {"name": "登录页", "path": "/login", "keyComponents": ["Input", "Button"]},
            {"name": "工作台", "path": "/dashboard", "keyComponents": ["MetricCard", "Chart"]},
            {"name": "列表页", "path": "/list", "keyComponents": ["Table", "Filter"]},
            {"name": "详情页", "path": "/detail/:id", "keyComponents": ["Form", "Timeline"]},
            {"name": "设置", "path": "/settings", "keyComponents": ["Form", "Tabs"]},
        ],
        "userFlows": [
            {"name": "核心管理流", "steps": ["登录 → 工作台 → 列表 → 详情 → 编辑"]},
            {"name": "数据洞察流", "steps": ["登录 → 工作台 → 图表 → 钻取"]},
        ],
        "style": "flat",
        "colorMood": "blue",
        "dataMode": "mock",
        "deployTarget": "vercel",
    },
    "C 端": {
        "name": "未命名项目",
        "pages": [
            {"name": "首页", "path": "/", "keyComponents": ["Hero", "CardList"]},
            {"name": "详情页", "path": "/detail/:id", "keyComponents": ["Image", "CTA"]},
            {"name": "个人中心", "path": "/me", "keyComponents": ["Avatar", "List"]},
        ],
        "userFlows": [
            {"name": "浏览-兴趣流", "steps": ["首页 → 浏览 → 详情 → 收藏 / 分享"]},
        ],
        "style": "glassmorphism",
        "colorMood": "purple",
        "dataMode": "mock",
        "deployTarget": "vercel",
    },
    "电商": {
        "name": "未命名项目",
        "pages": [
            {"name": "商城首页", "path": "/", "keyComponents": ["Banner", "ProductGrid"]},
            {"name": "商品详情", "path": "/product/:id", "keyComponents": ["Image", "Price", "CTA"]},
            {"name": "购物车", "path": "/cart", "keyComponents": ["ItemList", "Summary"]},
            {"name": "结算", "path": "/checkout", "keyComponents": ["Form", "Payment"]},
        ],
        "userFlows": [
            {"name": "核心购买流", "steps": ["浏览 → 加购 → 结算 → 支付"]},
        ],
        "style": "glassmorphism",
        "colorMood": "warm",
        "dataMode": "mock",
        "deployTarget": "vercel",
    },
    "工具": {
        "name": "未命名项目",
        "pages": [
            {"name": "主界面", "path": "/", "keyComponents": ["Input", "Output", "Action"]},
            {"name": "历史记录", "path": "/history", "keyComponents": ["List", "Filter"]},
        ],
        "userFlows": [
            {"name": "核心操作流", "steps": ["输入 → 触发 → 展示结果 → 导出"]},
        ],
        "style": "minimalist",
        "colorMood": "green",
        "dataMode": "static",
        "deployTarget": "vercel",
    },
    "_default": {
        "name": "未命名项目",
        "pages": [
            {"name": "首页", "path": "/", "keyComponents": ["Hero"]},
            {"name": "详情页", "path": "/detail/:id", "keyComponents": ["Card"]},
        ],
        "userFlows": [
            {"name": "核心浏览流", "steps": ["首页 → 列表 → 详情"]},
        ],
        "style": "flat",
        "colorMood": "blue",
        "dataMode": "mock",
        "deployTarget": "vercel",
    },
}
