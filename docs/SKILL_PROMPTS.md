# DemoForge · 6 Skill 完整 8 字段卡片

> 6 个 Skill 的完整定义（name / description / 输入 / 输出 / 调用条件 / 工具 / 失败处理 / 复用价值 / 多 Agent 协同）。
> 内容来自 `skills/<id>/SKILL.md`（含 YAML frontmatter），本文件是评审用整合版本。

---

## 1. skill-requirement-interview

```yaml
name: skill-requirement-interview
description: Turn client verbal briefs, text, images, and Figma URLs into a structured PRD with confidence scoring and clarifying questions.
metadata:
  version: "1.0.0"
  maturity: demo
```

### 1.1 名称与定位

- **名称**：`skill-requirement-interview`
- **定位**：Manager Agent 的核心 Skill，把客户的口述 / 文字 / 图片 / Figma URL 转化为结构化 PRD
- **核心价值**：让 AI 像资深 PM 一样主动反问，而不是被动等待
- **Agent 归属**：Manager（**仅** Manager 直接调用）

### 1.2 输入 Schema

```python
{
  "rawInput": str,        # 客户原始描述（必填）
  "inputType": str,       # "text" | "voice" | "image" | "figma_url"
  "context": {            # 业务上下文
    "industry": str,      # 行业
    "scenario": str,      # 演示场景
    "urgency": str        # 紧急度
  },
  "previousTurns": [      # 之前反问轮
    {"question": str, "answer": str}
  ]
}
```

### 1.3 输出 Schema

```python
{
  "prd": {                 # 推断出的 PRD（confidence < 0.8 时为 None）
    "name": str,
    "pages": [{"name": str, "path": str, "keyComponents": [str]}],
    "userFlows": [{"name": str, "steps": [str]}],
    "style": str,          # minimalist/glassmorphism/neomorphism/flat
    "colorMood": str,      # blue/green/purple/orange/red/neutral
    "dataMode": str,       # mock
    "deployTarget": str    # vercel
  } | None,
  "confidence": float,     # 0.0 ~ 1.0
  "clarifyingQuestions": [str],   # 主动反问 3-5 个
  "rationale": str         # 推断理由
}
```

### 1.4 调用条件

- Manager 在 `00:00 - 00:05` 收到客户输入后立即调用
- 最多 3 轮反问，每轮 3-5 个问题
- 当 `confidence >= 0.8` 时停止反问并输出 PRD
- 当 `confidence < 0.8` 且已达 3 轮时强制输出 PRD

### 1.5 依赖工具

- 行业模板库（4 行业：B 端 SaaS / 电商 / 工具 / 金融）
- 置信度算法（长度 35% + 关键词 35% + 历史 20% + 输入类型 10%）
- 行业问题库（4 行业 × 多组澄清问题）
- LLM 推理（推荐 Qwen-Plus / GPT-4o-mini）

### 1.6 失败处理

- 输入完全空白 → 反问"您能描述一下要做的是什么产品吗？"
- 输入与所有模板都不匹配 → 走 fallback PRD（基于项目名 + 行业推断）
- LLM 调用超时 → 用 mock LLM 的关键词匹配逻辑
- 客户在反问中明确表示"差不多了" → 强制输出 PRD（即使 confidence < 0.8）

### 1.7 复用价值

- 任何"客户模糊需求 → 结构化需求"场景
- FDE / SA / PM 在现场都可以用
- 不限于 demo，可用于一般产品需求访谈

### 1.8 与多 Agent 协同关系

- **直接消费者**：Manager（**唯一**）
- **下游影响**：Designer / Backend / Frontend 都依赖 PRD 准确度
- **失败代价**：高（整个 30 分钟流程崩盘）

---

## 2. skill-design-system-gen

```yaml
name: skill-design-system-gen
description: Convert a PRD into a complete design system: color tokens, typography, spacing, radii, shadows, 27-component manifest, Tailwind config, and page mockups.
metadata:
  version: "1.0.0"
  maturity: demo
```

### 2.1 名称与定位

- **名称**：`skill-design-system-gen`
- **定位**：把 PRD 翻译成可工程化的设计系统
- **核心价值**：用 4 风格 × 6 色 mood 模板，让 30 分钟产出专业级设计规范
- **Agent 归属**：Designer（**仅** Designer 直接调用）

### 2.2 输入 Schema

```python
{
  "prd": dict,            # 来自 Manager 的 PRD（含 style / colorMood）
  "stylePreference": {
    "visualStyle": str,    # minimalist/glassmorphism/neomorphism/flat
    "colorMood": str,      # blue/green/purple/orange/red/neutral
    "referenceDesigns": [str]   # 客户给的参考图 URL
  },
  "constraints": {
    "maxComponents": int,  # 默认 15
    "mustUseShadcn": bool  # 默认 True
  }
}
```

### 2.3 输出 Schema

```python
{
  "designTokens": {        # CSS 变量值
    "colors": {
      "primary": "#hex",
      "primary_hover": "#hex",
      "bg": "#hex",
      "surface": "#hex",
      "text": "#hex",
      "text_muted": "#hex",
      "border": "#hex",
      "accent": "#hex",
      "danger": "#hex",
      "success": "#hex",
      "warning": "#hex"
    },
    "typography": {"fontFamily": str, "scale": [int], "weight": {...}},
    "spacing": [int],      # 间距阶梯
    "radii": [int],        # 圆角阶梯
    "shadows": [str]       # 阴影模板
  },
  "componentManifest": [{"name": str, "variant": str, "count": int}],   # 15 组件
  "pageMockups": [str],    # 页面草图 URL 列表
  "tailwindConfig": dict  # Tailwind 配置文件
}
```

### 2.4 调用条件

- Designer 在 `00:08 - 00:12` 收到 PRD 后调用
- 必须在 12 分钟内完成（Frontend 阻塞等待）
- 4 风格 × 6 色 mood = 24 种预设组合

### 2.5 依赖工具

- 4 风格模板（glassmorphism / neomorphism / flat / minimalist）
- 6 色 mood 调色板
- 27 组件库 + 11 条合并规则
- LLM 推理（推荐 Claude Sonnet 4）
- AI 生图（FLUX / Seedream，可选）

### 2.6 失败处理

- visualStyle 不在支持列表 → fallback 到 `flat`
- colorMood 不在支持列表 → fallback 到 `blue`
- 组件清单 > 20 → 自动合并相似组件
- AI 生图超时 → 用占位灰盒草图

### 2.7 复用价值

- 任何 PRD → 设计系统的转化场景
- Figma 设计师可用
- 中小型项目的快速起手

### 2.8 与多 Agent 协同关系

- **上游**：Manager（PRD 输入）
- **下游消费者**：Frontend（阻塞）、QA（视觉对比基准）
- **输出契约**：是 Frontend 开始工作的硬条件

---

## 3. skill-component-implement

```yaml
name: skill-component-implement
description: Generate React/TSX page files from design tokens, component manifest, and mock API endpoints, with strict mockApi whitelist enforcement.
metadata:
  version: "1.0.0"
  maturity: demo
```

### 3.1 名称与定位

- **名称**：`skill-component-implement`
- **定位**：把设计稿 + 组件清单 + Mock API 转成可运行的 React/TSX 代码
- **核心价值**：mockApi 白名单强制防 LLM 幻觉 API 路径
- **Agent 归属**：Frontend（**仅** Frontend 直接调用）

### 3.2 输入 Schema

```python
{
  "page": {"name": str, "path": str, "layout": str},   # "centered-card" / "sidebar" / "full-canvas" 等
  "designTokens": dict,    # 来自 Designer
  "componentManifest": list,  # 来自 Designer
  "mockApi": {"endpoints": [str]},  # 来自 Backend Mock（白名单）
  "codeStyle": str         # "tailwind-inline" | "css-modules" | "styled-components"
}
```

### 3.3 输出 Schema

```python
{
  "files": [
    {"path": "app/login/page.tsx", "content": "..."},
    {"path": "components/Button.tsx", "content": "..."},
    ...
  ],
  "dependencies": ["tailwindcss", "@shadcn/ui", ...]
}
```

### 3.4 调用条件

- Frontend 在 `00:12 - 00:20` 收到 Token + manifest + API 后调用
- 一次调用 = 一个页面
- 5 个页面串行调用

### 3.5 依赖工具

- 6 组件模板类（form / list / card / button / hero / generic）
- Tailwind inline 注入（Design Token → className）
- LLM 推理（**关键**：推荐 Claude Sonnet 4 / GPT-4o）
- Browser 沙箱（可选，用于实时预览）

### 3.6 失败处理

- LLM 生成代码语法错误 → ESLint 自动修复；失败则重试（最多 2 次）
- shadcn 组件缺失 → 用 Radix UI 原生组件 + 自定义样式
- 样式与 Token 不一致 → QA 反馈重生成
- 引用未在白名单的 API → 强制报错，提示"API 路径必须来自 mockApi.endpoints"
- TypeScript 类型错误 → 自动添加 `any` 降级（仅 demo 模式）

### 3.7 复用价值

- 任何 Design Token + 清单 → 代码的转换
- 可单独用于代码生成原型
- shadcn 模板可复用

### 3.8 与多 Agent 协同关系

- **上游**：Designer（Token/清单）+ Backend Mock（API 白名单）
- **下游消费者**：QA（被审查）+ DevOps（被部署）
- **关键约束**：所有 API 引用必须在白名单内（防幻觉）

---

## 4. skill-mock-api-builder

```yaml
name: skill-mock-api-builder
description: Generate mock API routes and fake relational data for any data model, with foreign-key consistency and route merging above 30 endpoints.
metadata:
  version: "1.0.0"
  maturity: demo
```

### 4.1 名称与定位

- **名称**：`skill-mock-api-builder`
- **定位**：生成 mock API 路由和假数据
- **核心价值**：字段名驱动 faker，无需外部依赖
- **Agent 归属**：Backend Mock（**仅** Backend Mock 直接调用）

### 4.2 输入 Schema

```python
{
  "prd": dict,            # 页面 → 数据需求
  "dataModels": [
    {"name": str, "fields": [str]}   # 字段名列表（如 ["id", "name", "email", "createdAt"]）
  ],
  "complexity": str,      # "low" | "medium" | "high"
  "realism": str          # "mock" | "realistic"（后者用更真实的数据如公司名）
}
```

### 4.3 输出 Schema

```python
{
  "apiRoutes": [
    {"path": "/api/users", "method": "GET", "sampleResponse": {...}},
    {"path": "/api/users/:id", "method": "GET", "sampleResponse": {...}},
    ...
  ],
  "fakeData": {
    "User": [{...}, {...}, ...],
    "Order": [...],
    ...
  }
}
```

### 4.4 调用条件

- Backend Mock 在 `00:08 - 00:12` 收到 PRD 后调用（与 Designer 并行）
- 必须在 12 分钟内完成（Frontend 阻塞等待）

### 4.5 依赖工具

- 字段名驱动的 faker（"name" → 真实姓名，"email" → 真实邮箱，"phone" → 真实手机号）
- 数据关系自动连线（外键一致性）
- 路由合并策略（> 30 路由时折叠为 `?include=`）
- LLM 推理（推荐 GPT-4o-mini，可选）

### 4.6 失败处理

- 字段名不认识 → 默认用 faker 通用 fake
- 数据关系循环依赖 → 打破循环 + lazy loading
- API 路由 > 30 → 自动合并
- 假数据量太大 → 分页 + 懒加载

### 4.7 复用价值

- 任何"假 API + 假数据"生成
- 原型设计、Storybook 假数据
- E2E 测试夹具

### 4.8 与多 Agent 协同关系

- **上游**：Manager（PRD + dataModels）
- **下游消费者**：Frontend（白名单输入）+ QA（验证数据流）
- **关键契约**：必须输出 `apiRoutes` 列表给 Frontend 做白名单

---

## 5. skill-visual-diff-review

```yaml
name: skill-visual-diff-review
description: Deterministic 64-bit pHash-based visual diff between demo pages and design mockups, with real zlib PNG generation and three-tier decision rules.
metadata:
  version: "1.0.0"
  maturity: demo
```

### 5.1 名称与定位

- **名称**：`skill-visual-diff-review`
- **定位**：对 demo URL 与设计草图做视觉对比
- **核心价值**：64-bit pHash 确定性 + 纯 stdlib PNG（无外部依赖）
- **Agent 归属**：QA Reviewer（**仅** QA Reviewer 直接调用）

### 5.2 输入 Schema

```python
{
  "demoUrl": str,         # DevOps 部署的 URL
  "designRefs": [str],    # Designer 草图 URL 列表
  "pages": [str],         # 要验证的页面路径
  "viewports": [str],     # "desktop-1920" / "tablet-768" / "mobile-375"
  "interactionFlows": [{"name": str, "steps": [str]}]
}
```

### 5.3 输出 Schema

```python
{
  "overall": str,         # "pass" | "fail" | "warn"
  "visualDiff": [
    {
      "page": str,
      "viewport": str,
      "phash_distance": int,   # 0 = 相同
      "severity": str,         # "P0" | "P1" | "P2"
      "fix_suggestion": str
    }
  ],
  "interactionResults": [
    {
      "flow": str,
      "step": str,
      "status": str,         # "ok" | "broken"
      "console_errors": [str]
    }
  ],
  "screenshot_evidence": [str]   # 截图 URL
}
```

### 5.4 调用条件

- QA Reviewer 在 `00:22 - 00:25` DevOps 部署完后调用
- 最多 2 轮反馈循环
- 28 分钟硬截止

### 5.5 依赖工具

- Playwright（截图 + 点击）
- 64-bit SHA-256 pHash（确定性，相同输入永远相同输出）
- 真 PNG 生成（zlib + 标准 IHDR/IDAT/IEND 块）
- LLM 视觉理解（可选，推荐 Claude Sonnet 4）
- 三级决策规则（P0 阻断 / >20% 失败 / 通过）

### 5.6 失败处理

- Playwright 截图失败 → 重试 3 次；最终失败则跳过视觉对比，仅做交互验证
- 像素对比差异 > 20% → 自动反馈 Manager 重新派单给 Frontend
- 交互流中断 → 标记 P0 问题，立即反馈
- 页面加载超时（>10s）→ 标记性能问题
- 28 分钟硬截止 → 保留最高保真度版本 + 标注"已知问题"

### 5.7 复用价值

- 任何"截图对比"需求
- 视觉回归测试
- A/B 测试结果分析
- 设计稿 vs 实现对比

### 5.8 与多 Agent 协同关系

- **上游**：DevOps（demo URL） + Designer（草图基准）
- **下游消费者**：Manager（反馈失败项 + 修复优先级）
- **关键约束**：最多 2 轮反馈循环，避免无限迭代

---

## 6. skill-deploy-preview

```yaml
name: skill-deploy-preview
description: One-click deploy to Vercel with Aliyun Edge fallback, including pure-stdlib PNG QR code generation and URL/QR deliverable package.
metadata:
  version: "1.0.0"
  maturity: demo
```

### 6.1 名称与定位

- **名称**：`skill-deploy-preview`
- **定位**：一键部署到 Vercel（带回退），生成 URL + QR
- **核心价值**：纯 stdlib PNG QR 编码器 + Vercel/Edge 双向回退
- **Agent 归属**：DevOps（**仅** DevOps 直接调用）

### 6.2 输入 Schema

```python
{
  "repoUrl": str,         # Git 仓库地址
  "branch": str,          # "main" / "develop" 等
  "framework": str,       # "nextjs" / "vite" / "remix"
  "targetPlatform": str,  # "vercel" | "aliyun-edge"
  "envVars": {str: str}   # 环境变量
}
```

### 6.3 输出 Schema

```python
{
  "previewUrl": str,      # "https://<slug>-<hash>.vercel.app"
  "qrCode": str,          # "data:image/png;base64,..."
  "deployTime": str,      # "30s"
  "buildLog": str,
  "fallback": str         # "" | "aliyun-edge"（回退平台）
}
```

### 6.4 调用条件

- DevOps 在 `00:28 - 00:30` 收到整合后的仓库后调用
- 必须 < 60s 完成
- Vercel 失败 2 次后回退到 Aliyun Edge

### 6.5 依赖工具

- Vercel CLI（推荐）
- 阿里云 Edge Functions（备选）
- Git
- 纯 stdlib PNG QR 编码器（zlib + struct）
- QR 容错级别 L（7%）

### 6.6 失败处理

- Vercel 部署失败（超时）→ 重试 2 次；失败则回退到阿里云 Edge
- 构建错误 → 回滚到上一个成功版本 + 通知 Manager
- 环境变量缺失 → 从 Skill 配置中心补齐
- URL 被防火墙拦截 → 生成多个备用 URL（不同 CDN 节点）
- 客户要求回滚 → `git revert` + Vercel rollback + 通知 Manager

### 6.7 复用价值

- 任何"代码 → URL"部署场景
- Vercel / 阿里云 Edge 部署
- QR 生成（不依赖第三方库）

### 6.8 与多 Agent 协同关系

- **上游**：Manager（仓库地址 + 部署指令）
- **下游消费者**：客户（拿到 URL）+ QA Reviewer（用 URL 验证）
- **关键交付**：URL 是整个 30 分钟流程的最终产物

---

## 6 Skill × 4 维度 矩阵

| Skill | 输入复杂度 | 输出大小 | 阻塞下游 | 失败容忍度 |
|---|---|---|---|---|
| skill-requirement-interview | 低 | 1 KB | Manager → 全部 | 高（可 fallback） |
| skill-design-system-gen | 中 | 5-10 KB | Frontend（强阻塞） | 中（fallback 风格） |
| skill-component-implement | 高 | 50-100 KB | QA（强阻塞） | 中（重试 2 次） |
| skill-mock-api-builder | 中 | 10-20 KB | Frontend（强阻塞） | 高（fallback 字段） |
| skill-visual-diff-review | 高 | 20-50 KB | Manager（反馈循环） | 高（最多 2 轮） |
| skill-deploy-preview | 低 | 1 KB QR | 客户 | 低（最后一道） |

---

> DemoForge · Mavis 协作出品
