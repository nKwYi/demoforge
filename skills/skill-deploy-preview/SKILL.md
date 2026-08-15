---
name: skill-deploy-preview
description: One-click deploy to Vercel with Aliyun Edge fallback, including pure-stdlib PNG QR code generation and URL/QR deliverable package.
metadata:
  version: "1.0.0"
  maturity: demo
---

# skill-deploy-preview

> 一键部署到边缘节点，生成可访问 URL。

---

## 1. 名称与定位

- **名称**：`skill-deploy-preview`
- **定位**：一键部署到边缘节点，生成可访问 URL
- **核心价值**：让 demo 30 秒内从仓库变成客户可点击的 URL
- **Agent 归属**：DevOps Agent（**仅** DevOps 直接调用）

---

## 2. 输入 Schema

```json
{
  "repoUrl": "git@github.com:demoforge/xxx.git",
  "branch": "main",
  "framework": "nextjs",
  "targetPlatform": "vercel | aliyun_edge",
  "envVars": {
    "OPENAI_API_KEY": "sk-xxx"
  }
}
```

---

## 3. 输出 Schema

```json
{
  "previewUrl": "https://demoforge-abc123.vercel.app",
  "qrCode": "https://cdn.../qr.png",
  "buildLogs": "https://...",
  "deployTime": "12s"
}
```

---

## 4. 调用条件

- **触发时机**：QA 验证通过后（或超过 28 分钟时）
- **前置条件**：
  - Git 仓库可访问
  - 部署平台账号已配置
  - 客户端环境变量已就绪

---

## 5. 依赖工具

| 工具 | 用途 |
|---|---|
| Vercel CLI / 阿里云 Edge CLI | 部署 |
| Git | 代码推送 |
| GitHub Actions / GitLab CI | 自动化 |
| QRCode 生成库 | 二维码 |

---

## 6. 失败处理

| 失败场景 | 对策 |
|---|---|
| Vercel 部署失败（超时） | 重试 2 次；失败则回退到阿里云 Edge |
| 构建错误 | 回滚到上一个成功版本 + 通知 Manager |
| 环境变量缺失 | 从 Skill 配置中心补齐 |
| URL 被防火墙拦截 | 生成多个备用 URL（不同 CDN 节点） |
| 客户要求回滚 | `git revert` + Vercel rollback + 通知 Manager |
| 部署平台配额耗尽 | 切换到备选平台（Vercel → 阿里云 Edge） |

---

## 7. 复用价值

**跨场景复用**：
- 可用于任何 web 项目的"一键部署"
- 可作为独立工具：输入 Git URL，输出可访问 URL
- 支持多平台：Vercel / Netlify / 阿里云 / 腾讯云

**独立开源潜力**：**极高**。是开发者刚需。

**典型复用场景**：
- Preview Deploy（PR 自动部署）
- 演示 / 路演（快速部署到公网）
- 内部 staging 环境
- 客户验收环境

---

## 8. 与多 Agent 协同关系

- **调用方**：DevOps Agent
- **输出消费者**：
  - **客户**（拿到 URL）
  - **QA Worker**（用 URL 验证）

---

## 9. 实现要点

**关键设计**：
- 多平台适配层（Vercel / 阿里云 Edge / Netlify 统一接口）
- 自动降级链（首选 → 备选 → 应急）
- 环境变量模板管理（按 framework 分类）
- QR Code 自动生成（PNG + SVG 双格式）

**质量保证**：
- 部署超时监控（> 60s 报警）
- URL 健康检查（部署后立即验证）
- 构建产物校验（关键文件存在性）

**性能优化**：
- 并行部署到多平台（取最快成功）
- 构建缓存（按 commit hash 复用）
- 增量部署（仅变更文件）

---

> 由 DemoForge Agent 团队定义 · Apache 2.0
