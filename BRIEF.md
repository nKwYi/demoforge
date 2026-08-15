# DemoForge · 500 字作品简介

> **GOAI Agent Infra 赛道 · 独立参赛方案** · 截止 2026-08-16

---

## 项目名称

**DemoForge** —— Demo（演示原型）+ Forge（锻炉），把 FDE 现场出 demo 能力产品化、规模化、可复用化。

## 问题与场景

FDE（Forward Deployed Engineer）是 2024-2026 最热新职业（Palantir / OpenAI / Scale AI / Salesforce 大规模扩招，OpenAI 年薪 90-140 万 RMB）。FDE 的核心能力是**现场出 demo**——客户口述需求，30 分钟内交付可运行原型。

传统 FDE 模式三大痛点：**贵**（资深 FDE 年薪百万+）、**慢**（单 demo 1-2 周）、**不可规模化**（每个 demo 都要从头来）。

## 核心解决方案

DemoForge 把 FDE 现场出 demo 能力封装为 **6 Agent + 6 Skill** 的多 Agent 团队：

| 角色 | 职责 |
|---|---|
| **Manager** | 客户唯一接口：拆任务、派工人、合产物、报进展 |
| **Designer** | PRD → Design Token + 组件清单 + 页面草图 |
| **Frontend Engineer** | Token + 清单 → 可运行 React 代码 |
| **Backend Mock** | PRD → mock API + 假数据，让 demo 真实可交互 |
| **QA Reviewer** | 视觉对比 + 交互验证 + 响应式检查 |
| **DevOps** | Git + CI/CD + 一键部署到边缘节点 |

**30 分钟时序**：00:00 客户口述 → 00:05 PRD 锁定 → 00:20 多 Agent 并行实现 → 00:30 拿到可访问 URL。

底层跑在 **HiClaw（AgentTeams）** 多 Agent 框架上：基于 Matrix 协议通信、Worker 无凭证安全模型、Element 聊天室原生集成。

## 创新点与差异化

| 维度 | 传统方案（v0 / Bolt / Lovable） | DemoForge |
|---|---|---|
| 架构 | 单 Agent 黑盒 | 多 Agent 协同（Manager-Worker） |
| 能力沉淀 | 一次性生成 | 6 Skill 独立可复用 |
| 介入方式 | 离线生成 | 客户全程 Matrix 房间参与 |
| 凭证安全 | 暴露 Worker 凭证 | HiClaw Worker 无凭证网关 |
| 适配场景 | 通用 web | FDE 现场 30 分钟出 demo |

## 开放 / 复用价值

6 个 Skill 全部按 Apache 2.0 协议独立开源：

- `skill-requirement-interview` → 任何 AI PM 助手可用
- `skill-design-system-gen` → 任何 Figma AI 插件可用
- `skill-component-implement` → 任何设计转代码工具可用
- `skill-mock-api-builder` → 任何前端提效项目可用
- `skill-visual-diff-review` → 任何 CI/CD 视觉测试可用
- `skill-deploy-preview` → 任何 web 项目一键部署可用

## 当前进展

- D1 完成：项目骨架 + 6 Agent Identity + 6 Skill 8 字段文档
- D2 进行中：HiClaw 架构映射 + Manager SOP 设计
- D3 计划：30 分钟时序图 + 架构图 + Demo 视频脚本
- D4 计划：PPT 完稿 + Q&A 弹药库
- D5 计划：8/16 提交

— DemoForge · Mavis 协作出品 · Apache 2.0
