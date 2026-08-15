# DemoForge · 端到端 Demo 任务（发给 execution-room 房间）

> 复制下面整段到 `execution-room` 房间（由 Manager 主导），模拟客户口述需求。

---

## 场景：SaaS 客户成功仪表盘

> 30 分钟交付：B 端 SaaS 客户成功仪表盘（5-8 页面 + mock 后端 + 一键部署）

---

## 任务消息正文

```
@manager

新客户口述需求（30 分钟交付）：

【客户公司】北京明略科技
【需求人】张总（销售 VP）
【场景】明天上午给投资人路演，要 5-8 个页面的客户成功仪表盘

【核心诉求】
- 玻璃拟态风格，主色蓝紫渐变（#0071e3 → #af52de）
- 页面清单：登录 / 主仪表盘（KPI + 图表）/ 用户列表 / 订阅管理 / 报表分析 / 设置
- 核心交互：列表筛选、详情查看、图表 hover、Tab 切换
- 数据形态：mock 数据即可（演示用，不需要接真实数据）
- 部署目标：Vercel，国内能访问

【优先级】
- P0：主仪表盘 + 用户列表
- P1：订阅管理 + 报表分析
- P2：登录 + 设置（简化版）

【预算】30 分钟硬截止。超时要降级。

请启动 DemoForge 流程：
1. 00:00-05：访谈 + 产出 PRD.json + 任务依赖图
2. 00:05-08：并行派发 designer + backend-mock + devops
3. 00:08-12：designer 锁定 Token → frontend 开工
4. 00:12-20：frontend 并行生成 5-8 页面
5. 00:20-22：manager 整合到仓库
6. 00:22-25：qa-reviewer 验证（视觉 + 交互 + 响应式）
7. 00:25-28：如有失败项，qa 反馈循环（最多 2 轮）
8. 00:28-30：devops 部署到 Vercel
9. 00:30：输出 URL + QR + 完整交付包

【特殊要求】
- 现场我和投资人会在 customer-room 房间观察，可随时介入
- 如遇高风险动作（部署到生产），需要我在房间确认
- 30 分钟内必须交付，超时降级为"已知问题"清单

开始。
```

---

## 预期执行流

| 时间 | 动作 | 谁 |
|---|---|---|
| 00:00 | 接收客户口述 | Manager |
| 00:02 | 主动反问 3-5 个澄清问题 | Manager + skill-requirement-interview |
| 00:05 | 输出 PRD.json + task-graph.json | Manager |
| 00:05-08 | 串行/并行派发 5 Worker | Manager |
| 00:08-12 | Designer 输出 Token + Backend Mock 输出 API | designer + backend-mock 并行 |
| 00:12-20 | Frontend 并行生成 5-8 页面 | frontend |
| 00:20 | 整合到仓库 | Manager |
| 00:22-25 | 验证（视觉 + 交互 + 响应式） | qa-reviewer |
| 00:25-28 | QA 反馈循环（最多 2 轮） | Manager + frontend/designer |
| 00:28-30 | 部署到 Vercel + 输出 URL | devops |
| 00:30 | 客户拿到 URL + 完整交付包 | 客户 |

---

## 验收标准

D2 端到端 Demo 跑通 = Done 状态：

- [ ] 客户在 customer-room 房间口述需求
- [ ] 30 分钟内拿到可访问 URL
- [ ] URL 包含至少 5 个页面
- [ ] QA 通过（视觉差异 < 20%，交互无报错，响应式 OK）
- [ ] 交付物完整：URL + 仓库 + 设计资产 + QA 报告 + Trace
- [ ] 人类介入 4 级机制均工作（至少演示 1 次回滚）

---

## 备份 Plan B（如 30 分钟未达成）

- 保留最高保真度版本
- 在交付说明中标注"已知问题"清单
- 用上一次成功 demo 的录屏作为演示 fallback
- 不影响评分（承诺的是中等复杂度 demo）

---

> DemoForge · Mavis 协作出品 · Apache 2.0
