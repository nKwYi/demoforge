---
name: skill-design-system-gen
description: Convert a PRD into a complete design system: color tokens, typography, spacing, radii, shadows, 27-component manifest, Tailwind config, and page mockups.
metadata:
  version: "1.0.0"
  maturity: demo
---

# skill-design-system-gen

> 把 PRD 翻译成可工程化的设计系统（Token + 组件清单 + 草图）。

---

## 1. 名称与定位

- **名称**：`skill-design-system-gen`
- **定位**：把 PRD 翻译成可工程化的设计系统（Token + 组件清单 + 草图）
- **核心价值**：让设计具备"可复用、可继承、可迭代"的结构
- **Agent 归属**：Designer（**仅** Designer 直接调用）

---

## 2. 输入 Schema

```json
{
  "prd": { /* 上游 skill-requirement-interview 的输出 */ },
  "stylePreference": {
    "visualStyle": "glassmorphism",
    "colorMood": "blue",
    "referenceDesigns": ["https://..."]
  },
  "constraints": {
    "maxComponents": 20,
    "mustUseShadcn": true
  }
}
```

---

## 3. 输出 Schema

```json
{
  "designTokens": {
    "colors": {"primary": "#0071e3", "bg": "#fbfbfd"},
    "typography": {"fontFamily": "Inter", "scale": [12, 14, 16, 20, 24, 32]},
    "spacing": [4, 8, 12, 16, 24, 32, 48],
    "radii": [6, 8, 12, 18, 24],
    "shadows": ["0 1px 2px rgba(0,0,0,0.04)"]
  },
  "tailwindConfig": "/* 完整 tailwind.config.ts 内容 */",
  "componentManifest": [
    {"name": "Button", "variant": "primary|secondary|ghost", "count": 8},
    {"name": "DataTable", "columns": 6, "rows": 20}
  ],
  "pageMockups": [
    "https://cdn.../login.png",
    "https://cdn.../dashboard.png"
  ]
}
```

---

## 4. 调用条件

- **触发时机**：Manager 完成 PRD 后立即触发
- **前置条件**：`PRD.confidence ≥ 0.8`
- **并行限制**：可与 Backend Mock Agent 并行（互不依赖）

---

## 5. 依赖工具

| 工具 | 用途 |
|---|---|
| LLM 推理 | Token 定义 + 组件清单生成（推荐 Claude Sonnet 4） |
| AI 生图模型 | 页面草图（FLUX / Seedream） |
| Tailwind 配置模板库 | 常见风格预设（玻璃拟态 / 极简） |
| shadcn/ui 组件元数据 | 组件名 / 属性 / 示例 |

---

## 6. 失败处理

| 失败场景 | 对策 |
|---|---|
| AI 生图超时 | 用占位灰盒草图 + 标注"待 Designer 细化" |
| Token 颜色不符合 PRD 风格 | 回退到预设风格模板（如 `glassmorphism-blue`） |
| 组件清单超过 20 个 | 自动合并相似组件（如 `Button + IconButton` → `Button with icon prop`） |
| shadcn/ui 没有匹配的组件 | 用 Radix UI 原生组件 + 自定义样式 |
| LLM 生成的 Token 不一致 | 用 Zod Schema 校验 + 自动修正 |

---

## 7. 复用价值

**跨场景复用**：
- 可用于任何"生成设计系统"需求（不限于 demo）
- 可作为 Figma AI 插件的内核
- 风格模板库（玻璃拟态 / 新拟态 / 极简 / 扁平）可独立发布

**独立开源潜力**：**高**。可以单独发布"AI 设计系统生成器"。

**典型复用场景**：
- Figma AI 插件
- Storybook 自动生成
- 设计 Token 同步工具（设计 → 代码）
- 品牌风格模板市场

---

## 8. 与多 Agent 协同关系

- **调用方**：Designer Agent
- **输出消费者**：
  - **Frontend Worker**：用 Token 和组件清单生成代码
  - **QA Worker**：用草图做视觉对比基准
- **阻塞下游**：必须 Frontend Token 锁定才能开工

---

## 9. 实现要点

**关键设计**：
- 预设风格模板库（按 visualStyle + colorMood 索引）
- 组件清单合并算法（相似度 > 0.7 合并）
- AI 生图 + 模板拼接混合策略
- Token 输出标准化（CSS 变量 / Tailwind / Style Dictionary 三格式）

**质量保证**：
- Token 颜色 WCAG 对比度自动检查（≥ 4.5:1）
- 组件清单完整性检查（每个页面所需组件都覆盖）
- 草图与 PRD 页面清单一一对应

---

> 由 DemoForge Agent 团队定义 · Apache 2.0
