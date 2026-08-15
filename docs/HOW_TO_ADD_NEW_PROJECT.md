# DemoForge · 10 步加新项目

> 把一个新客户需求加入 DemoForge 跑通的完整流程。**不需要改任何 Python 代码**。

---

## 🎯 核心原则

**新项目 = 新 JSON 文件**。

`e2e_runner.py` 会自动从 `scenarios/*.json` 加载所有项目。`at/run_demo_task_message.md` 也会自动列出。

所以加新项目只需：
1. 复制一个最像的现有 JSON
2. 改字段
3. 跑 `python e2e_runner.py --project <新id>` 验证

---

## 📋 10 步流程

### Step 1：选最像的现有项目

| 你的项目类型 | 复制这个 |
|---|---|
| C 端 H5 | `scenarios/boba.json` |
| 移动 App | `scenarios/gym.json` |
| B 端 SaaS | `scenarios/saas.json` |
| 在线教育 | `scenarios/edu.json` |
| 医疗 | `scenarios/health.json` |
| 金融 | `scenarios/finance.json` |
| 长租公寓 | `scenarios/rental.json` |
| 旅行 | `scenarios/travel.json` |
| 物流 | `scenarios/logistics.json` |
| 兴趣社区 | `scenarios/community.json` |

### Step 2：复制 JSON

```bash
cp scenarios/boba.json scenarios/mynew.json
```

### Step 3：改基础字段

```json
{
  "id": "mynew",              ← 必填：项目 ID（小写英数）
  "scenario_id": "mynew",     ← 同 id
  "client_id": "MyClient-2026",
  "title": "我的新项目",
  "customer": {
    "name": "我的客户",
    "owner": "张三",
    "environment": "现场销售演示"
  }
}
```

### Step 4：改 brief（客户口述）

```json
"brief": {
  "raw_text": "我们客户是 XX 行业，要做 YY 系统的 demo。目标用户是 ZZ。需要 A/B/C/D/E 5 个页面。风格上希望 WW 风格，主色 XX 色。",
  "context": {
    "industry": "consumer",   ← 或 "B 端 SaaS"
    "scenario": "现场销售演示",
    "urgency": "30 分钟内"
  }
}
```

**`raw_text` 至少 100 字**，必须包含：
- 客户群体（年龄段 / 角色）
- 核心需求（产品类型）
- 页面清单（5 个）
- 风格倾向（至少提到风格关键词）

### Step 5：选 visualStyle（4 选 1）

| 风格 | JSON 值 | 适用 |
|---|---|---|
| 极简 | `"minimalist"` | 工具、SaaS、医疗、金融 |
| 毛玻璃 | `"glassmorphism"` | 高端 App、消费、视频 |
| 新拟态 | `"neomorphism"` | 教育、社区、社交 |
| 平面 | `"flat"` | 杂志、新闻、旅行 |

```json
"preferences": {
  "style": "minimalist",      ← 改成你的
  ...
}
```

### Step 6：选 colorMood（6 选 1）

| Mood | JSON 值 | 主色 |
|---|---|---|
| 蓝 | `"blue"` | `#3b82f6` |
| 绿 | `"green"` | `#22c55e` |
| 紫 | `"purple"` | `#a855f7` |
| 橙 | `"orange"` | `#f97316` |
| 红 | `"red"` | `#ef4444` |
| 中性 | `"neutral"` | `#737373` |

```json
"preferences": {
  ...
  "color_mood": "blue",       ← 改成你的
  ...
}
```

⚠️ 不要用 `gold` / `warm` / `indigo` 等 — 会被 fallback 到 blue。

### Step 7：定义 data_models（4 个实体）

每个 entity 至少 4 个字段，必含 `id` 和 `createdAt`：

```json
"data_models": [
  {"name": "User", "fields": ["id", "name", "phone", "joinedAt", "createdAt"]},
  {"name": "Order", "fields": ["id", "userId", "amount", "status", "createdAt"]},
  {"name": "Product", "fields": ["id", "name", "price", "category", "createdAt"]},
  {"name": "Store", "fields": ["id", "name", "address", "lat", "lng", "createdAt"]}
]
```

字段名驱动 faker（`name` → 真实姓名，`email` → 邮箱，`phone` → 手机号，`createdAt` → 时间戳）。

### Step 8：定义 page_hints（5 个页面）

```json
"page_hints": [
  {"name": "登录", "path": "/login", "keyComponents": ["Input", "Button"]},
  {"name": "首页", "path": "/home", "keyComponents": ["Card", "List"]},
  ...
]
```

组件名参考 shadcn 组件库：`Button` / `Input` / `Card` / `Dialog` / `Form` / `Table` / `Tabs` / `Avatar` / `Badge` / `Chart` / `Video` / `Map` / `Calendar` 等。

### Step 9：设置 expected_delivery

```json
"expected_delivery": {
  "brand": "MyBrand",                  ← 品牌名（必填）
  "vercel_slug": "mynew",              ← URL slug（必填，全小写）
  "preview_url_pattern": "https://mynew-XXXXXX.vercel.app",
  "preview_cdn_pattern": "https://cdn.mynew.example.com"
}
```

**注意**：`vercel_slug` 必须是全小写英数，**不能与已有项目冲突**（否则会重复）。

### Step 10：跑 e2e 验证

```bash
python e2e_runner.py --project mynew
```

期望输出：
```
00:00 客户口述：我的新项目
00:05 Manager 访谈完成 → confidence=0.XX
00:12 Designer 输出 Token: #XXXXXX + 15 组件
00:12 Backend Mock: 20 个 API + 4 实体 fake data
00:20 Frontend: 100 个文件生成
00:25 QA: overall=...
00:30 DevOps 部署完成: https://mynew-XXXXXX.vercel.app
✓ URL 干净: https://mynew-XXXXXX.vercel.app
✓ output\mynew_delivery.json
```

如果 `color_mood` / `style` 拼错会有 warning，按上面 Step 5/6 修正。

---

## 🆘 常见问题

### Q1: `color_mood` 拼写错了怎么办？

A: fallback 会落到 `blue`。看 warning 提示，参考 Step 6 表格改。

### Q2: URL 含 "demoforge" 怎么办？

A: 几乎不应该发生。如果发生：
- 检查 `vercel_slug` 字段
- 检查 `expected_delivery.preview_url_pattern` 是否含 `demoforge`

### Q3: 想跑全部项目（包括新的）？

A: `python e2e_runner.py` 即可。e2e_runner.py 自动发现 `scenarios/*.json`。

### Q4: 想改 6 个 Skill 本身怎么办？

A: 这不是"加项目"了，是改 Skill 实现。详见 [`SKILL_PROMPTS.md`](SKILL_PROMPTS.md) 和 `skills/<id>/core.py`。

### Q5: 部署到 AgentTeams 怎么用新项目？

A: 把新项目加到 `at/run_demo_task_message.md` 作为第 N 个任务，照样在 Team 房间发送即可。

### Q6: 想加一个完全不同的行业（如游戏 / 音乐 / 农业）？

A: 同样按 10 步走。视觉风格 + 色板 + 5 页面 + 4 实体 + 1 品牌 — 不变。

### Q7: 数据模型超过 4 个可以吗？

A: 可以，但 mock API 路由数 = 实体数 × 4（CRUD）。> 30 路由会自动合并。

---

## 🧪 完整验证脚本

```bash
# 1. JSON 格式校验
python -c "import json; json.load(open('scenarios/mynew.json')); print('OK')"

# 2. e2e 跑通
python e2e_runner.py --project mynew

# 3. 交付物校验
python verify_outputs.py

# 4. 跑测试
python smoke.py
```

全部通过 = 项目已成功加入。

---

## 📊 维护 checklist

加完新项目后建议同时更新：

- [ ] `scenarios/<id>.json` — 新项目 JSON
- [ ] `docs/SCENARIOS_CATALOG.md` — 加一行简介
- [ ] `at/run_demo_task_message.md` — 加第 N 个任务消息
- [ ] `PROGRESS.md` — 进度文档加一行
- [ ] `README.md` — 项目数字更新（如"10 场景" → "11 场景"）

---

> DemoForge · Mavis 协作出品
