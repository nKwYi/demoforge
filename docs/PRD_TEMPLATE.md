# DemoForge · 通用 PRD 模板

> 客户口述需求 → 结构化 PRD 的标准模板。
> 适用于任何产品 / 项目类型，不限于 demo。

---

## 📋 模板字段说明

| 字段 | 必填 | 含义 | 示例 |
|---|---|---|---|
| `id` | ✅ | 项目 ID（小写英数） | `boba` / `myapp` |
| `scenario_id` | ✅ | 同 id | `boba` |
| `client_id` | 可选 | 客户内部编号 | `BoBaGo-2026` |
| `title` | ✅ | 项目标题 | `BoBaGo 奶茶店会员系统` |
| `customer` | ✅ | 客户信息 | 见下 |
| `brief` | ✅ | 需求描述 | 见下 |
| `preferences` | ✅ | 视觉 / 技术偏好 | 见下 |
| `data_models` | ✅ | 数据模型定义 | 见下 |
| `page_hints` | 可选 | 页面清单 + 关键组件 | 见下 |
| `expected_delivery` | ✅ | 预期交付 | 见下 |

---

## 📄 完整模板（复制即用）

```json
{
  "id": "<project_id>",
  "scenario_id": "<project_id>",
  "client_id": "<ClientName-YYYY>",
  "title": "<项目中文标题>",
  "customer": {
    "name": "<客户全称>",
    "owner": "<联系人>",
    "environment": "<演示场景，如现场销售演示 / 客户拜访 / 投资人路演>"
  },
  "brief": {
    "raw_text": "<客户原始口述，至少 100 字，包含：客户群体、核心需求、页面数量、风格倾向>",
    "context": {
      "industry": "<consumer | B 端 SaaS>",
      "scenario": "<演示场景>",
      "urgency": "<30 分钟内 | 当天 | 本周>"
    }
  },
  "preferences": {
    "style": "minimalist | glassmorphism | neomorphism | flat",
    "color_mood": "blue | green | purple | orange | red | neutral",
    "framework": "nextjs | vite | remix",
    "must_use_shadcn": true
  },
  "data_models": [
    {"name": "<Entity>", "fields": ["id", "name", "createdAt", "..."]}
  ],
  "page_hints": [
    {"name": "<页面名>", "path": "/<path>", "keyComponents": ["<Component1>", "<Component2>"]}
  ],
  "expected_delivery": {
    "brand": "<品牌名>",
    "vercel_slug": "<url-slug>",
    "preview_url_pattern": "https://<slug>-XXXXXX.vercel.app",
    "preview_cdn_pattern": "https://cdn.<slug>.example.com"
  }
}
```

---

## 🎨 4 视觉风格选择指南

| 风格 | 适用场景 | 视觉特征 |
|---|---|---|
| `minimalist` | 工具类、SaaS、医疗、金融、To B | 白底、平面、克制的阴影、清晰的排版 |
| `glassmorphism` | 高端 App、消费、视频、音乐 | 半透明卡片、模糊背景、大圆角、深色 |
| `neomorphism` | 教育、社区、社交、To C 软性 | 软阴影、内嵌感、立体但温柔 |
| `flat` | 杂志、新闻、旅行、博客 | 纯色块、零阴影、强调排版和图片 |

---

## 🎨 6 颜色 mood 调色板

| Mood | 主色 hex | 适用 |
|---|---|---|
| `blue` | `#3b82f6` | 医疗、SaaS、物流、企业 |
| `green` | `#22c55e` | 消费、健康、运动、可持续 |
| `purple` | `#a855f7` | 教育、艺术、创意、女性 |
| `orange` | `#f97316` | 健身、旅行、温暖、活力 |
| `red` | `#ef4444` | 紧急、重要、餐饮 |
| `neutral` | `#737373` | 通用、工具、克制 |

---

## 📦 5 个数据模型（建议）

最小可用 demo 应包含 4 个数据模型：

1. **User**（用户）— 必备
2. **核心业务实体 × 2**（如 Order, Product）
3. **辅助实体**（如 Store, Category）

每个模型字段建议 ≥ 4 个，包括 `id` 和 `createdAt`。

---

## 📄 5 个页面（建议）

最小可用 demo 应包含 5 个页面：

1. **登录** / 入口页
2. **列表页**（如菜单、商品、订单）
3. **详情页**（如商品详情、订单详情）
4. **操作页**（如下单、表单）
5. **个人中心** / 设置

---

## ✅ 验证清单（提交前自检）

- [ ] 5 个页面都有名字 + 路径 + keyComponents
- [ ] 4 个数据模型都有 name + 字段列表
- [ ] style 是 4 选 1
- [ ] color_mood 是 6 选 1
- [ ] brand 唯一（不与已有项目冲突）
- [ ] vercel_slug 唯一（不与已有项目冲突）
- [ ] brief.raw_text 至少 100 字
- [ ] raw_text 中明确提到 5 个页面、目标用户、风格倾向

---

## 🧪 跑测试

```bash
# 验证 JSON 格式
python -c "import json; json.load(open('scenarios/<id>.json'))"

# 跑 e2e
python e2e_runner.py --project <id>
```

期望输出：
- 5 个页面 / 15 组件 / 20 API / 100 文件
- URL 干净（不含 demoforge）
- 输出文件 `output/<slug>_delivery.json`

---

## 💡 完整示例（参见现有项目）

- 入门（消费 C 端）→ `scenarios/boba.json`
- 移动 App → `scenarios/gym.json`
- B 端 SaaS → `scenarios/saas.json`
- 在线教育 → `scenarios/edu.json`
- 医疗 → `scenarios/health.json`
- 金融 → `scenarios/finance.json`
- 长租公寓 → `scenarios/rental.json`
- 旅行 → `scenarios/travel.json`
- 物流 → `scenarios/logistics.json`
- 兴趣社区 → `scenarios/community.json`

---

> DemoForge · Mavis 协作出品
