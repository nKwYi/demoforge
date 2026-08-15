# DemoForge · Agent Team 规范（D2 阶段产出）

> 取代旧的 `team_spec.json`，定义 DemoForge 6 Agent + 6 Skill 在 HiClaw（AgentTeams）上的完整映射。

---

## 1. Team 定义

```yaml
team:
  name: demoforge
  version: 1.0.0
  description: FDE 现场出 demo 的多 Agent 团队（GOAI Agent Infra 赛道参赛方案）
  primary_runtime: agentteams-real-llm
  worker_runtime: qwenpow  # Manager 调度用便宜模型
  worker_llm: claude-sonnet-4  # Worker 用强模型
  creation_policy:
    mode: parallel
    order: [manager, designer, frontend, backend-mock, qa-reviewer, devops]
    rule: Manager 在收到 team_spec 后并行创建 6 个 Agent
  team_leader:
    id: manager
    name: Manager Agent
    role: HiClaw Manager（内置）
    rule: Manager 是团队对外接口，不直接产出可执行代码
```

---

## 2. Agent 清单（6 个）

| ID | 名称 | HiClaw 角色 | 主 Skill | 上游 | 下游 |
|---|---|---|---|---|---|
| `manager` | Manager Agent | Manager | skill-requirement-interview | 客户 | 5 Worker |
| `designer` | Designer Agent | Worker | skill-design-system-gen | Manager | Frontend, QA |
| `frontend` | Frontend Engineer | Worker | skill-component-implement | Designer, Backend | QA |
| `backend-mock` | Backend Mock | Worker | skill-mock-api-builder | Manager | Frontend |
| `qa-reviewer` | QA Reviewer | Worker | skill-visual-diff-review | DevOps | Manager |
| `devops` | DevOps Agent | Worker | skill-deploy-preview | Manager | QA, 客户 |

每个 Agent 的完整 Identity 见 `agents/<id>/Agent.md`。

---

## 3. Skill 清单（6 个）

| ID | 调用方 | 触发条件 | 输出消费者 |
|---|---|---|---|
| `skill-requirement-interview` | Manager | 客户首条消息到达 | Manager（产出 PRD） |
| `skill-design-system-gen` | Designer | PRD.confidence ≥ 0.8 | Frontend + QA |
| `skill-component-implement` | Frontend | Token + Manifest + Mock API 就绪 | Manager + QA + DevOps |
| `skill-mock-api-builder` | Backend Mock | PRD.dataMode = "mock" | Frontend + QA |
| `skill-visual-diff-review` | QA Reviewer | demoUrl 可访问 | Manager（反馈循环） |
| `skill-deploy-preview` | DevOps | QA 通过 或 28 分钟硬截止 | 客户 + QA |

每个 Skill 的 8 字段（name/inputs/outputs/conditions/tools/failures/reuse/collab）见 `skills/<id>/SKILL.md`。

---

## 4. 端到端 Workflow

```mermaid
graph TD
    C[客户口述需求] -->|00:00| M[Manager]
    M -->|00:02| I[skill-requirement-interview]
    I -->|PRD.confidence ≥ 0.8| P[PRD.json]
    P -->|00:05| T[task-graph.json]
    T -->|00:08| D[Designer Agent]
    T -->|00:08| B[Backend Mock Agent]
    D -->|skill-design-system-gen| TK[Design Token + Manifest + 草图]
    B -->|skill-mock-api-builder| API[Mock API + 假数据]
    TK -->|00:12| F[Frontend Engineer]
    API -->|00:12| F
    F -->|skill-component-implement| C2[React 代码]
    C2 -->|00:20| MG[Manager 整合到仓库]
    MG -->|00:22| OPS[DevOps Agent]
    OPS -->|skill-deploy-preview| URL[可访问 URL]
    URL -->|00:22| Q[QA Reviewer]
    Q -->|skill-visual-diff-review| QR[QA 报告]
    QR -->|失败项| M
    M -->|00:25-28| R[修复循环 最多 2 轮]
    R -->|00:30| END[客户拿到交付包]
```

**硬截止**：28 分钟（修复循环最多 2 轮），30 分钟必须交付。

---

## 5. Matrix 房间协议

| 房间 | 成员 | 用途 |
|---|---|---|
| **customer-room** | 客户 + Manager + 客户专属 Worker | 客户口述 / 实时对话 |
| **execution-room** | Manager + 5 Worker | 任务派发与协同（主要工作房间） |
| **qa-room** | Manager + QA Reviewer + 修复 Worker | QA 反馈循环 |

**消息格式**：
```json
{
  "type": "task_dispatch | status_update | result | error | human_interrupt",
  "from": "manager | designer | frontend | backend | qa | devops",
  "to": ["manager", "frontend"],
  "payload": { /* 任务/结果/错误 */ },
  "trace_id": "uuid",
  "timestamp": "ISO-8601"
}
```

---

## 6. Manager 任务拆解 SOP

| 阶段 | 动作 | 依赖 | 输出 |
|---|---|---|---|
| 00:00 | 接收客户输入 | - | rawInput |
| 00:02 | skill-requirement-interview 主动反问 | rawInput | clarificationQuestions |
| 00:05 | 输出 PRD.json + task-graph.json | clarificationAnswers | PRD |
| 00:05-08 | 按 task-graph 并行派发 5 Worker | PRD | worker_dispatch_messages |
| 00:08-20 | 监听 Worker 上报 + 每 5 分钟汇报 | - | progress_report |
| 00:20 | 整合 Worker 产出到仓库 | worker_outputs | merged_repo |
| 00:22 | 派 QA Reviewer | merged_repo | qa_request |
| 00:25 | QA 反馈循环（最多 2 轮） | qa_report | fix_dispatch |
| 00:28 | 派 DevOps 部署 | merged_repo | deploy_request |
| 00:30 | 输出最终交付清单 | deploy_url | delivery_package |

**失败回退路径**：
- Worker 上报超时（>5 min）：重派一次，仍失败则降级为串行
- QA 反馈循环超 2 轮：保留最高保真度版本 + 标注"已知问题"
- 客户要求回滚：触发 Git revert + Vercel rollback

---

## 7. 人类介入 4 级机制

| 级别 | 触发 | 行为 |
|---|---|---|
| **观察级** | 默认 | 客户加入 Matrix 房间看全过程 |
| **建议级** | 客户输入建议 | Manager 采纳后调整任务 |
| **审批级** | 高风险动作（如部署到生产） | 客户在房间点确认 |
| **回滚级** | 客户随时说"回滚" | Manager 触发 Git revert + Vercel rollback |

---

## 8. Worker 无凭证安全

通过 HiClaw 原生特性：
- Worker 不持有 Vercel Token / GitHub PAT
- 所有凭证通过 HiClaw 网关代理
- 凭证轮换不需要重启 Worker
- 审计日志自动记录所有凭证使用

---

## 9. 验收标准（D1 Done）

- [x] 6 Agent × 5 字段 Identity 文档（`agents/*/Agent.md`）
- [x] 6 Skill × 8 字段卡片（`skills/*/SKILL.md`）
- [x] 团队规范文件（本文档）
- [x] 500 字作品简介（`BRIEF.md`）
- [x] HiClaw 映射（§5）
- [x] Manager SOP（§6）
- [x] 失败回退路径（§6 末尾）
- [x] 人类介入 4 级机制（§7）

## 10. 下一步（D2 后半 + D3）

- [ ] 在 Docker 容器内改写 6 个 agent 的 `openclaw.json` + `Agent.md`（替换旧的 5 figmaflow + 5 opspilot agent）
- [ ] Manager 容器加装 `skill-requirement-interview` Skill
- [ ] 在 Matrix 房间创建 customer-room / execution-room / qa-room
- [ ] 端到端跑通一次（客户口述 → 30 分钟 → URL）
- [ ] 录制 3 分钟 Demo 视频

---

> 由 DemoForge Agent 团队定义 · Apache 2.0
