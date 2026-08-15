---
name: skill-visual-diff-review
description: Deterministic 64-bit pHash-based visual diff between demo pages and design mockups, with real zlib PNG generation and three-tier decision rules.
metadata:
  version: "1.0.0"
  maturity: demo
---

# skill-visual-diff-review

> 自动验证生成的 demo 是否符合设计规范，发现问题。

---

## 1. 名称与定位

- **名称**：`skill-visual-diff-review`
- **定位**：自动验证生成的 demo 是否符合设计规范，发现问题
- **核心价值**：代替人工 QA，把"好不好看"自动化
- **Agent 归属**：QA Reviewer（**仅** QA Reviewer 直接调用）

---

## 2. 输入 Schema

```json
{
  "demoUrl": "https://demoforge-xxx.vercel.app",
  "designRefs": ["https://cdn.../login.png"],
  "pages": ["/login", "/dashboard"],
  "viewports": ["desktop-1920", "tablet-768", "mobile-375"],
  "interactionFlows": [
    {
      "name": "login",
      "steps": ["输入邮箱", "输入密码", "点击登录", "跳转"]
    }
  ]
}
```

---

## 3. 输出 Schema

```json
{
  "overall": "pass | fail",
  "visualDiff": [
    {
      "page": "/login",
      "diffScore": 0.95,
      "status": "pass"
    },
    {
      "page": "/dashboard",
      "diffScore": 0.82,
      "status": "fail",
      "issues": ["颜色偏差", "按钮对齐"]
    }
  ],
  "interactionResults": [
    {
      "flow": "login",
      "steps": 4,
      "passed": 4,
      "failed": 0
    }
  ],
  "consoleErrors": [],
  "report": "https://cdn.../qa-report.md",
  "screenshots": ["https://cdn.../login-desktop.png"]
}
```

---

## 4. 调用条件

- **触发时机**：DevOps 部署完成后
- **前置条件**：`demoUrl` 可访问
- **反馈循环**：最多 2 轮（硬截止 28 分钟）

---

## 5. 依赖工具

| 工具 | 用途 |
|---|---|
| Playwright | 浏览器自动化（截图 + 点击） |
| 像素对比算法 | SSIM 或感知哈希（pHash） |
| LLM 视觉理解（可选） | 理解偏差并生成修复建议（推荐 Claude Sonnet 4） |
| 截图存储 | OSS / S3 |

---

## 6. 失败处理

| 失败场景 | 对策 |
|---|---|
| Playwright 截图失败 | 重试 3 次；最终失败则跳过视觉对比，仅做交互验证 |
| 像素对比差异 > 20% | 自动反馈 Manager 重新派单给 Frontend Worker |
| 交互流中断（按钮无响应） | 标记 P0 问题，立即反馈 |
| 页面加载超时（>10s） | 标记性能问题，附带优化建议 |
| Demo URL 不可访问 | 触发 DevOps 重新部署 + 重试 |
| 28 分钟硬截止 | 保留最高保真度版本 + 标注"已知问题" |

---

## 7. 复用价值

**跨场景复用**：
- 可用于任何"视觉回归测试"场景
- 可作为 CI/CD 的视觉测试 Gate
- 支持多种对比算法（精确像素 / 感知哈希 / LLM 理解）

**独立开源潜力**：**中高**。可作为付费 SaaS（按截图量计费）。

**典型复用场景**：
- CI/CD 视觉回归
- 多浏览器 / 多设备兼容性测试
- 设计系统一致性审计
- A/B 测试视觉差异分析

---

## 8. 与多 Agent 协同关系

- **调用方**：QA Reviewer Agent
- **反馈回路**：QA 报告 → Manager → 重新派单给对应 Worker
- **硬截止**：QA 反馈循环最多 2 轮，避免无限迭代

---

## 9. 实现要点

**关键设计**：
- 像素对比阈值可调（默认 0.85）
- LLM 视觉理解作为二阶段增强（仅在 diff > 0.15 时启用，节省成本）
- 多视口并发截图（Playwright 多 context）
- 交互流录制（用于回放 + 调试）

**质量保证**：
- 视觉 diff 评分校准（与人工 QA 对齐）
- 假阳性过滤（动画 / 加载态导致的临时差异）
- 优先级自动判定（P0 阻断 / P1 重要 / P2 建议）

**性能优化**：
- 并发截图（多视口同时）
- 增量 diff（只对比变化部分）
- 截图压缩（WebP + srcset）

---

> 由 DemoForge Agent 团队定义 · Apache 2.0
