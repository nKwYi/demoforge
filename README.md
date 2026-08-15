# DemoForge — 6 Agent × 6 Skill 自动化 Demo 工厂

> **GOAI · Agent Infra 赛道 · 独立参赛方案**

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB.svg?logo=python&logoColor=white)](pyproject.toml)
[![Status](https://img.shields.io/badge/Status-Competition_Ready-success.svg)](#)
[![Live Demo](https://img.shields.io/badge/Live_Demo-nkwyi.github.io%2Fdemoforge-blueviolet.svg)](https://nkwyi.github.io/demoforge/agentteam.html)
[![Repo](https://img.shields.io/badge/Repo-github.com%2FnKwYi%2Fdemoforge-181717.svg?logo=github)](https://github.com/nKwYi/demoforge)

[**🚀 AgentTeam Live Demo**](https://nkwyi.github.io/demoforge/agentteam.html) · [**📦 仓库**](https://github.com/nKwYi/demoforge) · [**📑 技术细节全文档**](demoforge.html) · [**📜 运行手册**](at/AGENTTEAMS_RUNBOOK.md)

![DemoForge Hero](docs/screenshots/hero.jpg)

> **TL;DR（200 字简介）**
> DemoForge 把 FDE 工程师「现场出 demo」的能力封装为标准化的 Agent 协作流程：6 个业务 Agent 全职责分工、6 个 Skill 全参数化（品牌/行业/视觉风格/配色），客户口述需求 → 30 分钟 → 拿到可访问的高保真原型 URL。10 个跨行业场景全跑通（奶茶/健身/SaaS/教育/医疗/金融/租房/旅行/物流/社区），零外部 Python 依赖，纯 stdlib + python-pptx（仅交付物）。技术栈：Python 3.8+ / 原生 HTML+CSS+JS / Mock HTTP 工具网关 / GitHub Pages 一键部署。完整运行手册 + 12 节 152 节点技术细节全文档见仓库。

---

这是一个面向初赛提交的最小可运行 demo。用户只提供客户的口述需求和少量初始上下文，AgentTeams 中的 6 个业务 LLM Agent（Manager + 5 Worker）通过 HTTP mock 工具网关主动查询客户简报、参考设计、mock API 和部署数据；创建 Team 时由 manager 创建独立 TeamLeader Worker `demoforge-leader` 负责调度协作，完成零人工 30 分钟 demo 闭环。

完整运行手册见 [at/AGENTTEAMS_RUNBOOK.md](at/AGENTTEAMS_RUNBOOK.md)。
全量技术细节遍历（12 节、152 节点）见 [demoforge.html](demoforge.html)。

## Demo 要证明什么

1. AgentTeams 可以创建并管理 6 个职责明确的业务 LLM Agent，并在创建 Team 时生成 1 个独立 TeamLeader Worker。
2. Worker 在 Docker 中也能通过 HTTP 工具网关主动取证，不依赖宿主机目录。
3. 三个不同行业的客户需求分三次独立处理，贴近真实现场演示节奏。
4. 6 个 Skill 全部参数化（`brand` / `vercel_slug` / `style` / `color_mood`），同一套代码可应对 C 端 H5 / 移动 App / B 端 SaaS 三种类型。

## 🎯 10 场景已跑通（e2e 验证）

| # | 行业 | 客户代号 | 风格 | 配色 | e2e 交付 URL |
|---|---|---|---|---|---|
| 1 | C 端 H5 | boba — 奶茶店会员 | 毛玻璃 | 橙 | https://bobago-59c168ef.vercel.app |
| 2 | 移动 App | gym — 健身房训练 | 毛玻璃 | 橙 | https://fitpulse-afdc1bcb.vercel.app |
| 3 | B 端 SaaS | saas — 跨境电商后台 | 新拟态 | 蓝紫 | https://globalgo-2bc8d214.vercel.app |
| 4 | 教育 | edu — 在线学习 | 新拟态 | 紫 | https://learnflow-7a5dfad9.vercel.app |
| 5 | 医疗 | health — 互联网医院 | 极简 | 蓝 | https://medicare-095e488d.vercel.app |
| 6 | 金融 | finance — 财富管理 | 毛玻璃 | 橙 | https://wealthnest-b570d80f.vercel.app |
| 7 | 租房 | rental — 长租公寓 | 新拟态 | 蓝 | https://homebase-149b0b4a.vercel.app |
| 8 | 旅行 | travel — 周末游 | 扁平 | 橙 | https://voyago-bdae67c4.vercel.app |
| 9 | 物流 | logistics — 货运跟踪 | 毛玻璃 | 蓝 | https://trackpilot-798fad51.vercel.app |
| 10 | 社区 | community — 邻里 | 新拟态 | 橙 | https://hearth-f605e82b.vercel.app |

> 所有 URL 均为 `e2e_runner.py --time-scale=0` 一键产出，纯净无 "demoforge" 残留；详见 `output/<slug>_delivery.json` 10 份交付物。

## Demo 场景

| 场景 ID | 客户类型 | 预期交付 |
| --- | --- | --- |
| `boba` | C 端 H5 — 奶茶店会员系统 | 5 页面 + 20 API + 15 组件 + 100 文件 + URL |
| `gym` | 移动 App — 健身房训练高保真 | 同上结构，毛玻璃风格 |
| `saas` | B 端 SaaS — 跨境电商后台 | 同上结构，新拟态 + 蓝紫渐变 |

完整客户口述和初始上下文见 `scenarios/<id>.json`。

## 核心 Agent

| Agent | 作用 | 关键 Skill | 工具 |
| --- | --- | --- | --- |
| OpsPilot-style TeamLeader | 创建 Team 时由 manager 生成的独立 Worker，名称固定为 `demoforge-leader` | 由 manager 创建 | 无直接工具调用 |
| Manager | 在 manager 房间独立处理客户口述，产出 PRD | `skill-requirement-interview` | `mock_brief` |
| Designer | 把 PRD 翻译为 Token + 组件清单 + 草图 | `skill-design-system-gen` | `mock_brief`, `mock_reference` |
| Backend Mock | 生成 mock API + 假数据 | `skill-mock-api-builder` | `mock_brief`, `mock_database` |
| Frontend Engineer | Token + 清单 → React/TSX 页面代码 | `skill-component-implement` | `mock_brief`, `mock_reference`, `mock_database` |
| QA Reviewer | 视觉对比 + 交互验证 | `skill-visual-diff-review` | `mock_probe`, `mock_screenshot`, `mock_reference` |
| DevOps | 一键部署 + URL/QR | `skill-deploy-preview` | `mock_repo`, `mock_ci`, `mock_hosting` |

## 最短运行流程

### 离线 e2e（无需 AgentTeams，30 秒）

```bash
cd <DEMO_DIR>
python3 e2e_runner.py
```

输出 3 个不同行业的 demo URL，落到 `output/<slug>_delivery.json`。

### AgentTeams 完整流程（30 分钟）

1. 启动 mock 工具网关：

```bash
cd <DEMO_DIR>
python3 tools/mock_tool_server.py --host 0.0.0.0 --port 18089
```

2. 安装 AgentTeams，并按安装器引导完成 LLM/API Key/端口/运行时配置：

```bash
bash <(curl -sSL https://higress.ai/hiclaw/install.sh)
```

3. 找到 Docker 容器访问工具网关的地址：

```bash
docker inspect -f '{{range .NetworkSettings.Networks}}{{println .Gateway}}{{end}}' hiclaw-manager
docker exec -it hiclaw-manager curl http://<GATEWAY_IP>:18089/health
```

如果 manager 容器名不是 `hiclaw-manager`，按运行手册第 4 步先确认实际容器名。

4. 在 Element Web 打开 `manager` 房间，把 [at/create_agents_messages.md](at/create_agents_messages.md) 里的 `<MOCK_TOOL_BASE_URL>` 替换成 `http://<GATEWAY_IP>:18089` 后，将完整创建请求复制给 `manager`。创建请求已要求所有 Worker 使用 `qwenpow`（`copow`/`QwenPaw`）运行时，并由 `manager` 严格串行创建 5 个业务 Worker（designer -> backend-mock -> frontend -> qa-reviewer -> devops）；创建 Team 时再生成独立 TeamLeader Worker `demoforge-leader`。

5. 在 Element Web/Matrix 会话列表中找到名称以 `Team` 开头、对应 `demoforge` 的 Team 房间。进入房间后，在输入框先 `@<team_leader_name>` 选中带 leader 名字的成员，再把 [at/run_demo_task_message.md](at/run_demo_task_message.md) 中的第一条客户需求复制到这条 @ 消息里发送；等 URL 输出完成后，再用同样方式发送第二条。客户需求不要发给 `manager`。

## 项目结构

```
demoforge/
├── README.md                          ← 本文件
├── BRIEF.md                           ← 500 字作品简介
├── AGENT_TEAM_SPEC.md                 ← HiClaw 映射 + Manager SOP
├── PROGRESS.md                        ← 全量进度文档
├── LICENSE                            ← Apache 2.0
├── pyproject.toml                     ← Python 配置
├── conftest.py                        ← pytest 加载 + 6 Skill 注册
├── e2e_runner.py                      ← 端到端多项目验证
├── _smoke.py                          ← 独立 smoke test
├── _verify_outputs.py                 ← 交付物 JSON 校验
├── demoforge.html                     ← 12 节、152 节点技术细节全文档（给评审读）
├── agentteam.html                     ← ⭐ 6 Agent × 6 Skill 协作可视化（比赛主 demo）
│
├── agents/                            ← 6 Agent Identity
│   ├── manager/Agent.md
│   ├── designer/Agent.md
│   ├── backend-mock/Agent.md
│   ├── frontend/Agent.md
│   ├── qa-reviewer/Agent.md
│   └── devops/Agent.md
│
├── skills/                            ← 6 Skill 实现（YAML frontmatter + 8 字段）
│   ├── skill-requirement-interview/   ←  Manager 主动反问
│   ├── skill-design-system-gen/       ←  PRD → 设计系统
│   ├── skill-component-implement/     ←  设计 → 代码
│   ├── skill-mock-api-builder/        ←  假 API + 假数据
│   ├── skill-visual-diff-review/      ←  视觉回归
│   └── skill-deploy-preview/          ←  一键部署
│
├── at/                                ← ⭐ AgentTeam 部署
│   ├── AgentTeam.md                   ← Team 描述
│   ├── team_spec.json                 ← Team spec
│   ├── agentteams.env.example         ← 环境变量清单
│   ├── AGENTTEAMS_RUNBOOK.md          ← 完整运行手册
│   ├── create_agents_messages.md      ← Manager 创建脚本
│   ├── run_demo_task_message.md       ← 客户需求消息
│   └── nacos_registry_mock.json       ← Skill / AgentSpec 注册表 mock
│
├── scenarios/                         ← ⭐ 客户需求数据
│   ├── boba.json
│   ├── gym.json
│   └── saas.json
│
├── tools/                             ← ⭐ HTTP mock 工具网关
│   ├── __init__.py
│   ├── mock_tools.py                  ← 业务逻辑
│   ├── mock_tool_server.py            ← HTTP gateway (std lib)
│   ├── tool_catalog.json              ← 工具目录
│   └── MCP_MAPPING.md                 ← 未来 MCP 替换映射
│
├── setup/                             ← 离线部署 / 启动指南
│   ├── SETUP.md
│   ├── START_HERE.md
│   ├── cleanup_old_agents.md
│   ├── create_demoforge_team.md
│   └── run_demo_scenario.md
│
├── docs/                              ← 方案说明、Q&A、截图
│   ├── PROJECT.md
│   ├── SCENARIOS_CATALOG.md
│   ├── AGENT_PROMPTS.md
│   ├── SKILL_PROMPTS.md
│   ├── PRD_TEMPLATE.md
│   ├── MANAGER_INTERVIEW_QUESTIONS.md
│   ├── HOW_TO_ADD_NEW_PROJECT.md
│   └── screenshots/
│       └── hero.jpg                   ← ⭐ README 顶部 hero 图
│
├── CHANGELOG.md                       ← ⭐ 版本变更日志
├── CONTRIBUTING.md                    ← ⭐ 贡献者指南
├── .github/                           ← ⭐ 社区健康文件
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   └── PULL_REQUEST_TEMPLATE.md
│
├── assets/                            ← 预留：补充资源
└── output/                            ← e2e 跑出来的交付物 JSON
    ├── bobago_delivery.json
    ├── fitpulse_delivery.json
    ├── globalgo_delivery.json
    └── ... 7 more (<slug>_delivery.json)
```

## 后续替换点

| 当前内容 | 后续替换方向 |
| --- | --- |
| HTTP mock 工具网关 | 真实 MCP Server 或 Higress MCP 代理 |
| `scenarios/*.json` | 真实客户历史需求、参考设计、mock 数据库 |
| 5 个业务 Worker 的内联 AgentSpec/Skill | Nacos AI Registry 中的 Prompt、Skill、AgentSpec、AgentTeam Spec |
| `skills/*/SKILL.md` 评审材料 | 发布到 Nacos AI Registry 或 AgentTeams Skill Registry，由 Worker 按版本/标签动态加载 |
| `e2e_runner.py` 离线 e2e | 接入真实 LLM（OpenAI / Qwen / 通义）后做 A/B 验证 |

## License

Apache 2.0 — 详见 [LICENSE](LICENSE)。

Copyright 2026 DemoForge Authors.

## 变更日志

详见 [CHANGELOG.md](CHANGELOG.md)。

## 贡献

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。欢迎 issue / PR。
