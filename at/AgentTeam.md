# DemoForge AgentTeam

这个文件描述 DemoForge demo 使用的 Team 形态。主运行路径是 AgentTeams + 真实 LLM Worker + HTTP mock 工具网关。

## AgentTeams 运行时

| AgentTeams 概念 | Demo 设计 |
| --- | --- |
| Manager 房间 | 接收自包含的 Agent 创建消息 |
| Team 房间 | Matrix 会话列表中名称以 `Team` 开头；用户通过 `@<team_leader_name>` 发送客户需求 |
| TeamLeader Worker | 创建 Team 时由 manager 生成的独立 Worker `demoforge-leader` |
| Worker 房间 | 运行 5 个角色明确的业务 LLM Agent（Designer / Backend / Frontend / QA / DevOps） |
| Worker 运行时 | 统一使用 `qwenpow`（`copow`/`QwenPaw`） |
| 创建策略 | `manager` 串行创建 5 个业务 Worker；创建 Team 时再生成独立 TeamLeader Worker `demoforge-leader`；禁止把业务 Worker 指定为 leader |
| AgentSpec | 5 个业务 Worker 内联在 `at/create_agents_messages.md` |
| 客户需求输入 | `at/run_demo_task_message.md` 中的客户口述和初始上下文 |
| 工具调用 | HTTP mock 工具网关（`tools/mock_tool_server.py`） |
| Skill Registry | 当前运行时使用创建消息中的内联 Skill 语义；`skills/*/SKILL.md` 和 `at/nacos_registry_mock.json` 用于评审和后续替换 |

AgentTeams 组件经常运行在 Docker 中，因此运行时不依赖宿主机上的项目目录路径。Worker 通过 HTTP 地址访问工具网关，并根据 `scenario_id` 查询对应客户需求数据。当前 demo 不要求 Worker 读取宿主机上的 `skills/*/SKILL.md`；后续可把这些 Skill 发布到 Nacos AI Registry 或 AgentTeams Skill Registry，再由 Worker 按版本/标签动态加载。

## 工作流

1. **Manager** 在 `manager` 房间接收客户初始口述，调用 `skill-requirement-interview` 输出 `PRD.json`。
2. TeamLeader `demoforge-leader` 接收 Team 房间中的客户需求（已含 PRD 摘要），提取 `scenario_id` 和客户描述，并调度业务 Worker。
3. `Designer Agent` 读取 PRD，输出设计 Tokens、组件清单和页面草图（`skill-design-system-gen`）。
4. `Backend Mock Agent` 并行生成 mock API 路由和假数据（`skill-mock-api-builder`）。
5. `Frontend Engineer Agent` 拿到 Token + manifest + mock API 后，生成页面和组件代码（`skill-component-implement`）。
6. `QA Reviewer Agent` 进行视觉对比和交互验证（`skill-visual-diff-review`）；最多 2 轮自动修复循环。
7. `DevOps Agent` 一键部署并生成 URL + QR（`skill-deploy-preview`）。
8. TeamLeader 汇总最终交付包（PRD + Tokens + 文件清单 + URL + QR）回复给客户。

## Demo 场景

| 场景 | 类型 | 视觉风格 | 数据模型 | URL slug |
| --- | --- | --- | --- | --- |
| `boba` | C 端 H5 | minimalist · 薄荷绿 | User, Order, Product, Store | `bobago` |
| `gym` | 移动 App 高保真 | glassmorphism · 活力橙 | User, Workout, Exercise, Progress | `fitpulse` |
| `saas` | B 端 SaaS Web | neomorphism · 蓝紫渐变 | Merchant, Order, Product, Analytics | `globalgo` |

每个场景的完整客户口述和初始上下文见 `scenarios/<id>.json`。
