# DemoForge · 10 场景全清单

> 10 个虚拟客户场景，覆盖 C 端 / B 端 × 消费 / SaaS / 金融 / 医疗 / 教育 / 物流 / 社区 等。

每个场景是一份完整 `scenarios/<id>.json`，包含：
- 客户背景（行业 / 联系人 / 演示环境）
- 客户口述原文 + 上下文
- 视觉风格 + 颜色 mood + 框架
- 数据模型 + 页面清单
- 预期交付（品牌 / URL slug）

e2e_runner.py 自动从 `scenarios/*.json` 加载全部场景，无须改 Python 代码。

---

## 1. `boba` — BoBaGo 连锁奶茶店

| 字段 | 值 |
|---|---|
| 行业 | C 端 / 消费 |
| 类型 | C 端移动端 H5 |
| 风格 | minimalist · 薄荷绿 |
| 框架 | nextjs |
| 数据模型 | User, Order, Product, Store |
| 品牌 / slug | BoBaGo / `bobago` |
| 演示场景 | 现场销售演示 |

**客户口述**：
> 我们要给一家连锁奶茶店做会员系统 demo。客户群体是 18-30 岁的年轻人。需要登录、菜单浏览、下单、会员积分、门店查询 5 个页面。风格要年轻活泼，主色薄荷绿到桃粉的渐变。视觉上要让人想喝奶茶。

**页面**：登录 / 菜单 / 下单 / 积分 / 门店

---

## 2. `gym` — FitPulse 高端连锁健身房

| 字段 | 值 |
|---|---|
| 行业 | C 端 / 消费 |
| 类型 | 移动端 App 高保真原型 |
| 风格 | glassmorphism · 活力橙 |
| 框架 | nextjs |
| 数据模型 | User, Workout, Exercise, Progress |
| 品牌 / slug | FitPulse / `fitpulse` |
| 演示场景 | 投资人路演 |

**客户口述**：
> 高端连锁健身房客户，要做训练 App 高保真原型。目标用户是 25-40 岁白领。需要首页（今日训练）、训练详情、视频播放、个人中心、进度统计 5 个页面。iOS 17 风格，大圆角，毛玻璃卡片。活力橙 + 深灰。数据用 mock 即可，明天早上给投资人路演。

**页面**：首页 / 训练 / 训练详情 / 进度 / 我的

---

## 3. `saas` — GlobalGo 跨境电商 SaaS

| 字段 | 值 |
|---|---|
| 行业 | B 端 / SaaS |
| 类型 | B 端 SaaS Web 仪表盘 |
| 风格 | neomorphism · 蓝紫渐变 |
| 框架 | nextjs |
| 数据模型 | Merchant, Order, Product, Analytics |
| 品牌 / slug | GlobalGo / `globalgo` |
| 演示场景 | 客户成功演示 |

**客户口述**：
> 跨境电商客户，要做商家后台 demo。客户是 GMV 千万级的电商公司运营人员。需要登录、订单管理、商品管理、数据报表（多图表）、设置 5 个页面。B 端风格，密度高，新拟态。主色蓝紫渐变。shadcn 组件库优先。mock 数据即可，下周给客户演示。

**页面**：登录 / 订单管理 / 商品管理 / 数据报表 / 设置

---

## 4. `edu` — LearnFlow 在线教育

| 字段 | 值 |
|---|---|
| 行业 | C 端 / 消费 |
| 类型 | C 端 H5 + 在线教育 |
| 风格 | neomorphism · 薰衣草紫 |
| 框架 | nextjs |
| 数据模型 | Course, Lesson, User, Progress |
| 品牌 / slug | LearnFlow / `learnflow` |
| 演示场景 | 客户拜访 |

**客户口述**：
> 在线教育客户，要做学员端 demo。客户是 K12 + 职业教育的混合平台。目标用户是 6 岁到 35 岁的全年龄段学员。需要首页、课程目录、课程详情（视频 + 大纲）、个人学习中心、社区论坛 5 个页面。风格要友好但专业，主色薰衣草紫 + 暖橙辅色，圆角 + 微阴影。视频卡片要醒目。

**页面**：首页 / 课程目录 / 课程详情 / 学习中心 / 社区

---

## 5. `health` — MediCare 互联网医院

| 字段 | 值 |
|---|---|
| 行业 | C 端 / 消费 |
| 类型 | C 端 App + 互联网医院 |
| 风格 | minimalist · 蓝白 |
| 框架 | nextjs |
| 数据模型 | Doctor, Appointment, Prescription, Record |
| 品牌 / slug | MediCare / `medicare` |
| 演示场景 | 医院合作伙伴评审 |

**客户口述**：
> 互联网医院客户，要做患者端 demo。客户是三甲医院互联网医院项目。目标用户是 25-60 岁常见病患者。需要首页、医生目录、问诊室（视频）、电子处方、个人健康档案 5 个页面。视觉要传递专业、可信、温暖。蓝色 + 白色为主，绿色点缀关键操作。shadcn 优先。

**页面**：首页 / 医生目录 / 问诊室 / 电子处方 / 健康档案

---

## 6. `finance` — WealthNest 个人理财

| 字段 | 值 |
|---|---|
| 行业 | C 端 / 消费 |
| 类型 | C 端 App + 个人理财（深色） |
| 风格 | glassmorphism · 金橙强调 |
| 框架 | nextjs |
| 数据模型 | Portfolio, Product, Transaction, User |
| 品牌 / slug | WealthNest / `wealthnest` |
| 演示场景 | 金融科技展会 |

**客户口述**：
> 金融科技客户，要做个人理财 App demo。客户是持牌基金销售机构。目标用户是 30-50 岁中高净值用户。需要首页（资产总览）、产品列表、产品详情、交易记录、个人设置 5 个页面。深色模式为主，金色 / 翠绿强调涨跌。数字要醒目，毛玻璃卡片。

**页面**：首页 / 产品列表 / 产品详情 / 交易记录 / 个人设置

---

## 7. `rental` — HomeBase 长租公寓

| 字段 | 值 |
|---|---|
| 行业 | B 端 / SaaS |
| 类型 | B 端 SaaS + 长租公寓 |
| 风格 | neomorphism · 靛蓝 |
| 框架 | nextjs |
| 数据模型 | Property, Lease, Bill, Tenant |
| 品牌 / slug | HomeBase / `homebase` |
| 演示场景 | B 端销售演示 |

**客户口述**：
> 长租公寓客户，要做运营后台 demo。客户是 TOP 10 集中式长租公寓运营商。目标用户是公寓运营经理 + 房管员。需要登录、房源管理、租约管理、账单管理、运营报表 5 个页面。B 端风格，密度高，新拟态。主色靛蓝 + 暖灰。shadcn 组件库优先。表格、图表、表单密集。

**页面**：登录 / 房源管理 / 租约管理 / 账单管理 / 运营报表

---

## 8. `travel` — Voyago 旅行规划

| 字段 | 值 |
|---|---|
| 行业 | C 端 / 消费 |
| 类型 | C 端 App + 旅行规划（杂志风） |
| 风格 | flat · 暖橙 |
| 框架 | nextjs |
| 数据模型 | Destination, Itinerary, Collection, User |
| 品牌 / slug | Voyago / `voyago` |
| 演示场景 | 线下品牌活动 |

**客户口述**：
> 旅行规划客户，要做目的地发现 App demo。客户是精品定制旅游公司。目标用户是 25-45 岁中产、文艺女性为主。需要首页（编辑精选）、目的地列表、目的地详情（图文长文 + 行程）、行程规划、个人收藏 5 个页面。杂志风格，大图沉浸，衬线字体标题，暖色调（米白 + 砖红 + 森林绿）。

**页面**：首页 / 目的地列表 / 目的地详情 / 行程规划 / 个人收藏

---

## 9. `logistics` — TrackPilot 智慧物流

| 字段 | 值 |
|---|---|
| 行业 | B 端 / SaaS |
| 类型 | B 端 SaaS + 物流调度（深色） |
| 风格 | glassmorphism · 靛蓝 |
| 框架 | nextjs |
| 数据模型 | Vehicle, Order, Waybill, Alert |
| 品牌 / slug | TrackPilot / `trackpilot` |
| 演示场景 | 物流行业展会 |

**客户口述**：
> 智慧物流客户，要做调度中心 dashboard demo。客户是 TOP 5 第三方物流公司。目标用户是调度员 + 运营经理。需要登录、实时车辆地图、订单追踪、运单管理、异常告警 5 个页面。深色模式（长时间盯屏），实时数据，高密度图表。主色靛蓝 + 翠绿状态色。地图组件是核心。

**页面**：登录 / 实时地图 / 订单追踪 / 运单管理 / 异常告警

---

## 10. `community` — Hearth 兴趣社区

| 字段 | 值 |
|---|---|
| 行业 | C 端 / 消费 |
| 类型 | C 端 App + 兴趣社区 |
| 风格 | neomorphism · 蜜桃橙 |
| 框架 | nextjs |
| 数据模型 | Post, Topic, Comment, User |
| 品牌 / slug | Hearth / `hearth` |
| 演示场景 | 产品发布预热 |

**客户口述**：
> 兴趣社区客户，要做冷启动 demo。客户是面向 Z 世代的兴趣社区 App。目标用户是 16-28 岁学生 + 刚工作年轻人。需要首页（信息流）、话题广场、话题详情（瀑布流）、发布、个人主页 5 个页面。温暖、亲密、卡片化、双列瀑布流。暖色（蜜桃 + 抹茶 + 燕麦白）。圆角 16px+。

**页面**：首页信息流 / 话题广场 / 话题详情 / 发布 / 个人主页

---

## 加新场景（10 步流程）

详见 [HOW_TO_ADD_NEW_PROJECT.md](HOW_TO_ADD_NEW_PROJECT.md)

简版：
1. 复制 `scenarios/<id>.json`（从最像的现有场景改）
2. 改 `id` / `customer.name` / `brief.raw_text` / `expected_delivery.brand` / `expected_delivery.vercel_slug`
3. 跑 `python e2e_runner.py --project <new_id>` 验证
4. URL 干净 + Token 是 hex + 文件数 > 0 即可

---

## 场景 × 风格 × 颜色 总览

| 场景 | 风格 | 颜色 | 行业 | 终端 |
|---|---|---|---|---|
| boba | minimalist | green | 消费 | C 端 H5 |
| community | neomorphism | orange | 消费 | C 端 App |
| edu | neomorphism | purple | 消费 | C 端 H5 |
| finance | glassmorphism | orange | 消费 | C 端 App |
| gym | glassmorphism | orange | 消费 | C 端 App |
| health | minimalist | blue | 消费 | C 端 App |
| logistics | glassmorphism | blue | B 端 SaaS | B 端 Web |
| rental | neomorphism | blue | B 端 SaaS | B 端 Web |
| saas | neomorphism | purple | B 端 SaaS | B 端 Web |
| travel | flat | orange | 消费 | C 端 App |

覆盖：
- 4 视觉风格 × 3 主色（green/blue/orange/purple）= 12 组合
- 6 C 端 + 4 B 端
- 8 行业垂直（奶茶 / 健身 / SaaS / 教育 / 医疗 / 金融 / 公寓 / 旅行 / 物流 / 社区）

---

> DemoForge · Mavis 协作出品
