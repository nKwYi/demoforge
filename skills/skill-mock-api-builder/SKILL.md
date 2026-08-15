---
name: skill-mock-api-builder
description: Generate mock API routes and fake relational data for any data model, with foreign-key consistency and route merging above 30 endpoints.
metadata:
  version: "1.0.0"
  maturity: demo
---

# skill-mock-api-builder

> 自动生成 demo 用的 mock API + 假数据，让 demo 真实可交互。

---

## 1. 名称与定位

- **名称**：`skill-mock-api-builder`
- **定位**：自动生成 demo 用的 mock API + 假数据，让 demo 真实可交互
- **核心价值**：把"假的"做到"像真的"，让客户难以分辨 demo 与真实产品
- **Agent 归属**：Backend Mock Agent（**仅** Backend Mock 直接调用）

---

## 2. 输入 Schema

```json
{
  "prd": { /* 上游 PRD */ },
  "dataModels": [
    {"name": "User", "fields": ["id", "name", "email", "role"]},
    {"name": "Order", "fields": ["id", "userId", "total", "status"]}
  ],
  "complexity": "low | medium | high",
  "realism": "realistic | placeholder"
}
```

---

## 3. 输出 Schema

```json
{
  "apiRoutes": [
    {
      "path": "/api/users",
      "method": "GET",
      "response": "[{...}]"
    },
    {
      "path": "/api/orders",
      "method": "POST",
      "body": "{userId, ...}",
      "response": "{id, ...}"
    }
  ],
  "fakeData": {
    "users": [{...}],
    "orders": [{...}]
  },
  "dataRelationships": {
    "User.orders": "hasMany"
  }
}
```

---

## 4. 调用条件

- **触发时机**：PRD 锁定后立即触发（**与 Designer 并行**）
- **前置条件**：`PRD.dataMode = "mock"`

---

## 5. 依赖工具

| 工具 | 用途 |
|---|---|
| LLM 推理 | API schema 设计（推荐 GPT-4o-mini） |
| Faker.js | 假数据生成（姓名 / 邮箱 / 地址 / 数字等） |
| JSON Schema 库 | API 契约定义 |
| Next.js API Routes | 承载 |

---

## 6. 失败处理

| 失败场景 | 对策 |
|---|---|
| Faker.js 生成的数据不符合领域 | LLM 后处理（如生成真实公司名而非"John Doe"） |
| API 路由数量过多（>30） | 合并相近接口（如 `GET /users/:id` + `GET /users/:id/orders` → `GET /users/:id?include=orders`） |
| 数据关系复杂导致循环依赖 | 打破循环 + lazy loading |
| 假数据量太大导致首屏慢 | 分页 + 懒加载 |
| 假数据看起来太"假" | 用 LLM 生成更真实的文本（产品名 / 评论 / 地址） |

---

## 7. 复用价值

**跨场景复用**：
- 可用于任何"前端先于后端"的项目（避免阻塞前端开发）
- 可作为独立工具：输入 schema，输出 mock server
- 支持多种假数据源（JSON 文件 / In-memory / SQLite）

**独立开源潜力**：**高**。是前端工程刚需。

**典型复用场景**：
- 前端开发提效（不依赖后端）
- 演示 / 路演用 mock 数据
- 测试数据生成（CI / E2E）
- 原型设计工具的 mock backend

---

## 8. 与多 Agent 协同关系

- **调用方**：Backend Mock Agent
- **输出消费者**：
  - **Frontend Worker**：调用 API
  - **QA Worker**：验证数据流

---

## 9. 实现要点

**关键设计**：
- 领域模板库（电商 / SaaS / 工具 / 金融 各 5-10 套）
- 数据关系图自动推导（从 dataModels）
- Faker.js + LLM 后处理混合策略
- API 路由自动合并算法（防爆量）

**质量保证**：
- API 契约 JSON Schema 校验
- 假数据真实度评分（基于 LLM）
- 数据关系一致性检查（外键必存在）
- 假数据量控制（默认 20 条 / 实体）

**领域特定增强**：
- 电商：商品名 / 评论 / 物流单号
- SaaS：用户角色 / 权限 / 订阅状态
- 工具：操作日志 / 错误码
- 金融：交易流水 / 汇率

---

> 由 DemoForge Agent 团队定义 · Apache 2.0
