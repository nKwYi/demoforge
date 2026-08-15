---
name: skill-component-implement
description: Generate React/TSX page files from design tokens, component manifest, and mock API endpoints, with strict mockApi whitelist enforcement.
metadata:
  version: "1.0.0"
  maturity: demo
---

# skill-component-implement

> 把设计 Token + 组件清单 转成可运行的 React 代码。

---

## 1. 名称与定位

- **名称**：`skill-component-implement`
- **定位**：把设计 Token + 组件清单 转成可运行的 React 代码
- **核心价值**：保证生成的代码视觉保真度 ≥ 95%，且遵循工程最佳实践
- **Agent 归属**：Frontend Engineer（**仅** Frontend Engineer 直接调用）

---

## 2. 输入 Schema

```json
{
  "page": {
    "name": "登录页",
    "path": "/login",
    "layout": "centered-card | split | full-width"
  },
  "designTokens": { /* 上游 skill 输出 */ },
  "componentManifest": [ /* 上游 skill 输出 */ ],
  "mockApi": { /* Backend Mock 输出 */ },
  "codeStyle": "tailwind-css-modules | tailwind-inline | css-in-js"
}
```

---

## 3. 输出 Schema

```json
{
  "files": [
    {"path": "app/login/page.tsx", "content": "/* 完整代码 */"},
    {"path": "components/LoginForm.tsx", "content": "..."},
    {"path": "components/SocialButtons.tsx", "content": "..."}
  ],
  "dependencies": ["@radix-ui/react-dialog", "lucide-react"],
  "preview": "https://cdn.../login-screenshot.png"
}
```

---

## 4. 调用条件

- **触发时机**：Designer Token 锁定后
- **前置条件**：
  - `designTokens` 已就绪
  - `componentManifest` 已就绪
  - `mockApi` 已就绪（Backend Mock 已完成）
- **并行**：多个页面可并行（每个页面一个 Worker 实例）

---

## 5. 依赖工具

| 工具 | 用途 |
|---|---|
| LLM 推理（**关键**） | 代码生成质量决定 demo 质量（推荐 Claude Sonnet 4 / GPT-4o） |
| shadcn/ui CLI | 本地组件库安装 |
| React + TypeScript | 技术栈 |
| File system 工具 | 写文件 |
| ESLint | 代码质量检查 |

---

## 6. 失败处理

| 失败场景 | 对策 |
|---|---|
| LLM 生成代码语法错误 | ESLint 自动修复；失败则重试（最多 2 次） |
| shadcn/ui 安装失败 | 回退到 Radix UI 原生组件 |
| 样式与 Token 不一致 | QA Worker 捕获，反馈重生成 |
| 页面间状态不共享 | 引入 Zustand / Context |
| TypeScript 类型错误 | 自动添加 `any` 类型降级（**仅** demo 模式） |
| LLM 幻觉 API 路径 | 强制从 `mockApi` schema 选，不允许编造 |

---

## 7. 复用价值

**跨场景复用**：
- 可用于任何"设计稿 → 代码"需求（Figma → React、Sketch → Vue）
- 可作为 Claude Code / Cursor 等编程工具的扩展
- 支持多技术栈（React / Vue / Svelte）输出

**独立开源潜力**：**极高**。这是目前设计转代码赛道的核心引擎。

**典型复用场景**：
- Figma 插件：选中组件 → 生成代码
- Cursor 扩展：粘贴设计稿 → 生成组件
- Storybook 自动化：组件图 → 组件代码
- 设计系统迁移（Material → shadcn）

---

## 8. 与多 Agent 协同关系

- **调用方**：Frontend Engineer Agent
- **输入来源**：
  - Designer Worker（Token + Manifest）
  - Backend Mock Worker（Mock API）
- **输出去向**：
  - Manager Worker（整合到仓库）
  - QA Worker（验证）
  - DevOps Worker（部署）

---

## 9. 实现要点

**关键设计**：
- 多 LLM 并行投票（同一个页面 2-3 个 LLM 投票选最优）
- 代码片段 RAG 检索（从已知组件库选最匹配）
- 强制使用上游 schema（不允许 LLM 编造 API 路径或 Token）
- 增量生成（先生成骨架，再补细节）

**质量保证**：
- ESLint + Prettier 自动格式化
- TypeScript 严格模式（demo 模式可降级到 `any`）
- 视觉对比自动验证（与 Designer 草图 ≥ 95% 相似）

**性能优化**：
- 多页面并行生成（每页一个 LLM context）
- 公共组件提取（去重 Button / Card 等）
- 依赖去重 + 按需引入

---

> 由 DemoForge Agent 团队定义 · Apache 2.0
