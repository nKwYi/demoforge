# DemoForge · 6 Agent 创建消息（发给 Manager 房间）

> 复制下面整段到 `manager` 房间发送一次即可。消息内已包含 6 个 DemoForge Agent 的完整定义。

---

## 发送前准备

1. 确认 Manager 房间已打开（Element Web → `http://127.0.0.1:18088`）
2. 确认 LLM API Key 已配置（Manager 容器的 `openclaw.json`）
3. 确认已备份旧 10 agent（见 `SETUP.md` Step 1）

---

## 创建消息正文

```
请创建以下 6 个 DemoForge Agent（替代旧的 10 个 figmaflow + opspilot agent）：

### 1. Manager Agent (manager)
- ID: manager
- 角色: HiClaw Manager（团队的对外接口）
- LLM: Qwen-Plus / GPT-4o-mini
- 核心 Skill: skill-requirement-interview
- 工具: Matrix 房间管理、Element 客户端、LLM 推理、任务依赖图
- 能力: 需求访谈、PRD 解析、任务拆解、Worker 调度、冲突协调、进度汇报、QA 反馈循环调度
- 身份规范: 见 agents/manager/Agent.md

### 2. Designer Agent (designer)
- ID: designer
- 角色: HiClaw Worker
- LLM: Claude Sonnet 4
- 核心 Skill: skill-design-system-gen
- 工具: LLM 推理、AI 生图（FLUX/Seedream）、Tailwind 配置生成器、shadcn/ui 组件元数据
- 能力: 选择视觉风格、定义 Design Token、生成组件清单、产出低保真页面草图、生成 Tailwind 配置
- 上游: Manager (接收 PRD.json)
- 下游: Frontend Engineer + QA Reviewer
- 身份规范: 见 agents/designer/Agent.md

### 3. Frontend Engineer Agent (frontend)
- ID: frontend
- 角色: HiClaw Worker
- LLM: Claude Sonnet 4 / GPT-4o
- 核心 Skill: skill-component-implement
- 工具: React 18、Next.js 14/15、Tailwind CSS 3.4+、shadcn/ui、File system、ESLint
- 能力: 实现 React 组件、调用 shadcn/ui、组装页面 + 路由、对接 mock API、响应式布局
- 上游: Designer (Token) + Backend Mock (API)
- 下游: QA Reviewer + DevOps
- 身份规范: 见 agents/frontend/Agent.md

### 4. Backend Mock Agent (backend-mock)
- ID: backend-mock
- 角色: HiClaw Worker
- LLM: GPT-4o-mini
- 核心 Skill: skill-mock-api-builder
- 工具: LLM 推理、Faker.js、Next.js API Routes、JSON Schema
- 能力: 设计假 API schema、用 Faker.js 生成假数据、实现 Next.js API Routes、模拟业务流程
- 上游: Manager (接收 PRD.json)
- 下游: Frontend Engineer
- 身份规范: 见 agents/backend-mock/Agent.md

### 5. QA Reviewer Agent (qa-reviewer)
- ID: qa-reviewer
- 角色: HiClaw Worker
- LLM: Claude Sonnet 4
- 核心 Skill: skill-visual-diff-review
- 工具: Playwright、像素对比算法（SSIM/pHash）、LLM 视觉理解、截图存储
- 能力: 自动截图（多视口）、与 Designer 草图做像素对比、点击交互元素验证、生成结构化 QA 报告
- 上游: DevOps (接收 demo URL)
- 下游: Manager (反馈失败项)
- 身份规范: 见 agents/qa-reviewer/Agent.md

### 6. DevOps Agent (devops)
- ID: devops
- 角色: HiClaw Worker
- LLM: Qwen-Plus
- 核心 Skill: skill-deploy-preview
- 工具: Vercel CLI、阿里云 Edge Functions、Git、GitHub Actions、QRCode 生成库
- 能力: 初始化 Git 仓库、配置 CI/CD、触发构建与部署、生成可访问 URL、配置自定义域名
- 上游: Manager (接收整合后的仓库地址)
- 下游: QA Reviewer + 客户
- 身份规范: 见 agents/devops/Agent.md

---

### 创建顺序
按以下顺序创建（前一个就绪后再创建下一个，确保资源稳定）：
1. manager（重新配置）
2. designer
3. frontend
4. backend-mock
5. qa-reviewer
6. devops

### Matrix 房间
请自动创建以下房间：
- customer-room: 客户 + Manager（用于客户口述需求）
- execution-room: Manager + 5 Worker（用于任务派发与协同）
- qa-room: Manager + QA Reviewer + 修复 Worker（用于 QA 反馈循环）

### 创建策略
- mode: parallel (designer/frontend/backend-mock/qa-reviewer/devops 可并行创建)
- verification: 每个 agent 创建后验证健康再创建下一个
- timeout: 每个 agent 创建最多 5 分钟

完成后请报告 6 个 agent 的状态。
```

---

## 验证清单

发送后等 30 秒，检查：

- [ ] Manager 房间出现 6 个 agent 状态变更消息
- [ ] `http://127.0.0.1:18888` 看到 6 个 agent 都显示 Online
- [ ] execution-room 里有 Manager + 5 Worker
- [ ] customer-room 里有 Manager
- [ ] qa-room 里有 Manager + QA Reviewer

---

> DemoForge · Mavis 协作出品 · Apache 2.0
