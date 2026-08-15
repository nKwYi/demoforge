# DemoForge · 项目总说明

> 完整 PRD / 提示词 / 场景 / Agent / Skill 文档入口。
>
> 本目录的所有 MD 文档都按"提交到比赛 + 上传 GitHub"标准写好，可直接作为评审材料。

---

## 📑 文档目录

| 文件 | 内容 | 何时读 |
|---|---|---|
| **[PROJECT.md](PROJECT.md)** | 本文件 — 总入口 | 第一次看 |
| **[SCENARIOS_CATALOG.md](SCENARIOS_CATALOG.md)** | 10 个虚拟场景全清单（口述 + 风格 + 数据模型） | 选场景 / 加场景时 |
| **[AGENT_PROMPTS.md](AGENT_PROMPTS.md)** | 6 Agent 完整系统提示词（可直接贴给 LLM） | 部署到 AgentTeams 时 |
| **[SKILL_PROMPTS.md](SKILL_PROMPTS.md)** | 6 Skill 完整 8 字段卡片 | 评审 / Skill 注册时 |
| **[PRD_TEMPLATE.md](PRD_TEMPLATE.md)** | 通用 PRD 模板（填表即用） | 给客户前 / Manager 访谈前 |
| **[MANAGER_INTERVIEW_QUESTIONS.md](MANAGER_INTERVIEW_QUESTIONS.md)** | Manager 反问问题库（4 行业 × 多问） | Manager 主动澄清时 |
| **[HOW_TO_ADD_NEW_PROJECT.md](HOW_TO_ADD_NEW_PROJECT.md)** | 10 步加新项目流程 | 团队要加新客户时 |

---

## 🎯 1. 项目概述

**DemoForge** 是一个 6-Agent + 6-Skill 团队，封装 FDE（Forward Deployed Engineer）现场出 demo 的完整能力。

**核心价值**：客户口述需求 → **30 分钟** → 拿到可访问的高保真原型 URL + 完整交付包。

**不依赖**：
- 真实 LLM（mock LLM 已可跑通 30 分钟时序）
- 真实部署（Vercel 部署是 mock，可换真 Vercel CLI）
- 真实数据库（faker + 内存生成假数据）
- 真实图片（zlib + struct 生成真 PNG mock 截图）

**依赖**：Python 3.8+ 标准库（**零外部依赖**）。

---

## 🤖 2. 6 Agent × 6 Skill 矩阵

| Agent | 核心 Skill | 上游 | 下游 |
|---|---|---|---|
| **Manager** | `skill-requirement-interview` | 客户 | 5 Workers |
| **Designer** | `skill-design-system-gen` | Manager | Frontend, QA |
| **Frontend** | `skill-component-implement` | Designer, Backend | QA |
| **Backend Mock** | `skill-mock-api-builder` | Manager | Frontend |
| **QA Reviewer** | `skill-visual-diff-review` | DevOps | Manager |
| **DevOps** | `skill-deploy-preview` | Manager | QA, 客户 |

详细身份 / 能力 / 工具 → `AGENT_PROMPTS.md`
详细 8 字段卡片 → `SKILL_PROMPTS.md`

---

## ⏱ 3. 30 分钟时序图

| 时间 | 动作 | 角色 | 工具调用 |
|---|---|---|---|
| 00:00 | 客户口述需求 | 客户 | — |
| 00:02 | Manager 主动反问 3-5 问 | Manager | `mock_brief.get_scenario` |
| 00:05 | 输出 `PRD.json` + 任务依赖图 | Manager | — |
| 00:08 | Designer / Backend Mock / DevOps 并行启动 | 3 Workers | 各自工具 |
| 00:12 | Frontend 启动（等 Token 锁定） | Frontend | `mock_reference.list_components` |
| 00:20 | Manager 整合所有 Worker 产出 | Manager | — |
| 00:22 | QA Reviewer 视觉对比 + 交互验证 | QA | `mock_probe.check_endpoint`, `mock_screenshot.capture` |
| 00:25-28 | QA 反馈循环（最多 2 轮自动修复） | QA + Frontend | 上述 |
| 00:28 | DevOps 部署 → 生成 URL + QR | DevOps | `mock_repo.commit`, `mock_ci.run`, `mock_hosting.deploy` |
| 00:30 | 客户拿到 URL + 完整交付包 | TeamLeader | — |

---

## 📦 4. 交付物结构

每个 demo 完成后会产出：

```text
output/
├── <slug>_delivery.json    ← 结构化交付包
└── ...
```

`<slug>_delivery.json` 包含：

| 字段 | 含义 |
|---|---|
| `prd` | 推断出的页面 / 流程 / 风格 / 颜色 |
| `designTokens` | 完整色板 / 字号 / 间距 / 圆角 / 阴影 |
| `componentCount` | 组件清单数量 |
| `apiRoutes` | Mock API 路由数量 |
| `fileCount` | 生成的代码文件数 |
| `qaResult` | QA 验证结果 (pass/fail/warn) |
| `previewUrl` | 部署 URL（格式：`https://<slug>-<hash>.vercel.app`） |
| `deployTime` | 部署耗时 |

---

## 🎨 5. 视觉风格与色板（4 × 6 = 24 组合）

**视觉风格**（4 个）：
- `minimalist` — 极简、扁平、白底
- `glassmorphism` — 毛玻璃、半透明、模糊
- `neomorphism` — 新拟态、软阴影、内嵌感
- `flat` — 平面设计、纯色块、无阴影

**颜色 mood**（6 个）：
- `blue` — 蓝
- `green` — 绿
- `purple` — 紫
- `orange` — 橙
- `red` — 红
- `neutral` — 中性灰

---

## 🔌 6. 工具集（HTTP Mock 网关）

`tools/` 目录下，10 个 mock 工具方法：

| 工具 | 方法 | 用途 | 未来 MCP 替换 |
|---|---|---|---|
| `mock_brief` | `get_scenario`, `list_preferences` | 客户简报 | `scenario.brief_lookup` |
| `mock_reference` | `list_styles`, `list_components` | 参考设计 | `design.reference_lookup` |
| `mock_database` | `list_models` | 数据模型 | `schema.data_models` |
| `mock_probe` | `check_endpoint` | 端点探活 | `synthetic_probe.check` |
| `mock_screenshot` | `capture` | 截图 | `screenshot.capture` |
| `mock_repo` | `commit` | 提交代码 | `git.commit` |
| `mock_ci` | `run` | CI 流水线 | `ci.run_pipeline` |
| `mock_hosting` | `deploy`, `list_deployments` | 部署 | `vercel.deploy_preview` |

启动网关：

```bash
python tools/mock_tool_server.py --host 0.0.0.0 --port 18089
```

详细替换路径 → `tools/MCP_MAPPING.md`

---

## 🚀 7. 快速开始

### 离线 e2e（30 秒，0 依赖）

```bash
python e2e_runner.py                       # 跑全部 10 场景
python e2e_runner.py --project boba        # 只跑一个
python e2e_runner.py --time-scale 1        # 真实 30 分钟（演示用）
```

### 验证 6 个 Skill 加载

```bash
python smoke.py
```

### 验证 10 个交付物 JSON

```bash
python verify_outputs.py
```

### 部署到阿里云 AgentTeams 平台

见 `../at/AGENTTEAMS_RUNBOOK.md`。

---

## 📊 8. 进度（D1-D5 + G1-G2）

- ✅ D1 项目骨架 + 12 个核心文档
- ✅ D2 HiClaw 映射 + 6 Skill 8 字段设计
- ✅ D3 6 Skill 实际实现（~170 KB Python，128/131 测试通过）
- ✅ D4 容器内注册 6 Agent（setup 指南就绪）
- ✅ D5 端到端验证：10 项目全跑通
- ✅ G1 通用化：业务代码 0 个硬编码
- ✅ G2 多场景验证：10 行业类型

详见 `../PROGRESS.md`

---

## 📜 9. License

Apache 2.0 — 详见 `../LICENSE`。

---

> DemoForge · Mavis 协作出品
