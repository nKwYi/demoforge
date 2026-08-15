# AgentTeams 客户需求消息

5 个业务 Worker、独立 TeamLeader Worker `demoforge-leader` 以及 `demoforge` Team 创建完成后，在 Element Web/Matrix 会话列表中找到名称以 `Team` 开头、对应 `demoforge` 的 Team 房间。

进入 Team 房间后，在输入框先输入并选中 `@<team_leader_name>`，再把下面的客户需求复制到这条 @ 消息里发送。**不要把客户需求发给 `manager`**。`manager` 用于创建和管理 Agent/Team；Team 房间中的 leader 用于接收业务任务并调度 Worker。

请逐个任务发送：先发送第一个客户需求，等 URL 完整输出后，再发送第二个。不要同时发送两条需求，避免 Team 并发调度时上下文和工具状态互相干扰。

每条消息只包含客户能自然提供的口述和少量初始上下文。设计 Token、mock API、参考设计、截图等信息应由 Agent 通过工具网关主动查询。

## 第一次任务：奶茶店会员 H5（BoBaGo）

```text
@<team_leader_name>

请让你的 Team 处理一条新的客户需求。

scenario_id: boba
客户：BoBaGo 连锁奶茶店
联系人：王女士
环境：现场销售演示

客户口述：
我们要给一家连锁奶茶店做会员系统 demo。客户群体是 18-30 岁的年轻人。
需要登录、菜单浏览、下单、会员积分、门店查询 5 个页面。
风格要年轻活泼，主色薄荷绿到桃粉的渐变。视觉上要让人想喝奶茶。
请在 30 分钟内给我一个可访问的高保真原型 URL，我要在客户现场直接展示。
```

等待 Team 输出 `https://bobago-XXXXXX.vercel.app` 形式的 URL。

## 第二次任务：健身房训练 App（FitPulse）

```text
@<team_leader_name>

请让你的 Team 处理第二条客户需求。

scenario_id: gym
客户：FitPulse 高端连锁健身房
联系人：李先生
环境：投资人路演

客户口述：
高端连锁健身房客户，要做训练 App 高保真原型。目标用户是 25-40 岁白领。
需要首页（今日训练）、训练详情、视频播放、个人中心、进度统计 5 个页面。
iOS 17 风格，大圆角，毛玻璃卡片。活力橙 + 深灰。
数据用 mock 即可，明天早上给投资人路演。
```

## 第三次任务：跨境电商 SaaS 后台（GlobalGo）

```text
@<team_leader_name>

请让你的 Team 处理第三条客户需求。

scenario_id: saas
客户：GlobalGo 跨境电商
联系人：赵女士
环境：客户成功演示

客户口述：
跨境电商客户，要做商家后台 demo。客户是 GMV 千万级的电商公司运营人员。
需要登录、订单管理、商品管理、数据报表（多图表）、设置 5 个页面。
B 端风格，密度高，新拟态。主色蓝紫渐变。shadcn 组件库优先。
mock 数据即可，下周给客户演示。
```

## 输出格式

每条需求完成后，TeamLeader 会回复：

```text
=== DemoForge delivery ===
scenario_id: boba
PRD: 5 pages, 4 entities
Design Tokens: primary=#22c55e, 12 typography scales
Components: 15
Mock API: 20 routes
Files: 100
URL: https://bobago-XXXXXX.vercel.app
QR: <data-url-png>
deployTime: 30s
QA: fail (visualDiff=5, interactions=1)  # 在 mock 环境下，QA 失败不影响最终交付
```

如果需要结构化交付包（含完整 PRD / Tokens / 组件清单 / 假数据），同时可执行：

```bash
python e2e_runner.py --project boba
# 输出 output/bobago_delivery.json
```
