# skill-mock-api-builder

> Auto-generate mock API routes + realistic fake data for demo backends — stdlib only, no Faker.js or pip install.

Backend Mock Agent 调用本 Skill，根据 PRD + dataModels 输出可直接交给前端 / QA 使用的 mock 后端规格。

---

## 用法

### 1. 通过 `skills/` 桥接包（推荐）

`skills/__init__.py` 会自动发现 `skill-*` 子目录并同时注册连字符名和下划线别名。所以下面两种写法等价：

```python
# 下划线写法（验收命令）
from skills.skill_mock_api_builder import run

# 连字符写法（与目录名一致）
from skills.skill-mock-api-builder import run
```

### 2. 直接用 importlib（不需要 `skills/__init__.py`）

```python
import importlib.util, os, sys
_HERE = os.path.join("skills", "skill-mock-api-builder")
spec = importlib.util.spec_from_file_location(
    "skill_mock_api_builder",
    os.path.join(_HERE, "__init__.py"),
    submodule_search_locations=[_HERE],
)
pkg = importlib.util.module_from_spec(spec)
sys.modules["skill_mock_api_builder"] = pkg
spec.loader.exec_module(pkg)
run = pkg.run
```

---

## 完整可运行示例

```python
from skills.skill_mock_api_builder import run

result = run({
    "prd": {"name": "Demo SaaS", "dataMode": "mock"},
    "dataModels": [
        {"name": "User",    "fields": ["id", "name", "email", "role", "createdAt"]},
        {"name": "Order",   "fields": ["id", "userId", "total", "status", "createdAt"]},
        {"name": "Product", "fields": ["id", "name", "price", "stock", "isActive"]},
    ],
    "complexity": "medium",   # low | medium | high  → 5 / 20 / 50 条/模型
    "realism":    "realistic",  # realistic | placeholder
})

print("API routes:", len(result["apiRoutes"]))
print("Fake data keys:", list(result["fakeData"].keys()))
print("Relationships:", result["dataRelationships"])
# -> API routes: 16 (15 CRUD + 1 sub-resource OR 15 + merged hints)
# -> Fake data keys: ['users', 'orders', 'products']
# -> Relationships: {'Order.User': 'belongsTo', 'User.orders': 'hasMany'}
```

---

## 输出 Schema

```json
{
  "apiRoutes": [
    {
      "path": "/api/users",
      "method": "GET",
      "response": "[{...}, ...]",
      "description": "List all User records (paginated)"
    },
    {
      "path": "/api/users",
      "method": "POST",
      "body": "{...}",
      "response": "{...}"
    },
    {
      "path": "/api/users/:id",
      "method": "GET",
      "response": "{...}",
      "queryParams": [{"name": "include", "value": "orders", "description": "..."}]
    }
  ],
  "fakeData": {
    "users":    [{"id": 1, "name": "张伟强", "email": "wei.qiang3@gmail.com", ...}, ...],
    "orders":   [{"id": 1, "userId": 1, "total": 4599.5, "status": "paid", ...}, ...],
    "products": [{"id": 1, "name": "智能数据 Pro", "price": 199.0, "stock": 42, ...}, ...]
  },
  "dataRelationships": {
    "Order.User":     "belongsTo",
    "User.orders":    "hasMany"
  }
}
```

每个 model 产生 5 条 CRUD 路由（list / create / detail / update / delete）。当总路由数 > 30 时，子资源路由（如 `GET /users/:id/orders`）会被合并到 detail 路由的 `?include=orders` 查询参数中（参考 SKILL.md 失败处理表）。

---

## 字段推断规则（`faker_local.py`）

| 字段名模式 | 生成值 |
|---|---|
| `id`, `uuid` | 自增整数 |
| `*At`, `createdAt`, `updatedAt` | ISO datetime |
| `is*`, `*Active`, `*Enabled` | bool |
| `*Id`, `*_id`（外键） | 目标表的真实 id（自动连线） |
| `*email*` | `firstname.lastnameNN@domain` |
| `*phone*`, `*mobile*` | 11 位中国大陆手机号 |
| `*address*` | 城市 + 区 + 街道 + 门牌 |
| `name`, `*Name` | 中文姓名（realistic）/ 英文姓名（placeholder） |
| `*company*`, `*org*` | 公司名 |
| `status`, `state` | 枚举池 |
| `role` | 角色池 |
| `price`, `total`, `amount`, `cost`, `fee` | 9.9 – 9999.0 浮点 |
| `count`, `quantity`, `stock`, `age` | 0 – 1000 整数 |
| `*url*`, `*image*`, `*avatar*` | picsum.photos 占位图 |
| `description`, `bio`, `content` | 中文短文 |
| 其他 | 中文片段（realistic）/ `sample_xxx_N`（placeholder） |

---

## 配置

`config` 字段（可选）：

| Key | 默认 | 说明 |
|---|---|---|
| `seed` | `42` | 假数据随机种子；同 seed 必出同结果 |
| `mock_llm` | `True` | Skill 不调 LLM（占位字段，与 _BASE_SPEC.md 对齐） |
| `openai_api_key` | — | 部署时启用真实 LLM（当前版本未使用） |
| `model` | — | 真实 LLM 模型名（当前版本未使用） |

---

## 失败处理

| 场景 | 策略 |
|---|---|
| 输入缺 `dataModels` / 字段类型错 | 抛 `SkillError`（输入验证） |
| 字段名非字符串 / 列表为空 | 抛 `SkillError` |
| 未知 `complexity` / `realism` | 抛 `SkillError` |
| 路由数 > 30 | 子资源路由合并到 `?include=`（在 `api_generator.py` 中） |
| 数据关系循环 | `_wire_foreign_keys` 打破循环，FK 指向 `None` |
| 假数据"太假" | `realism='placeholder'` 退化为 stub 字符串 |
| 任何执行期异常 | `handle_failure` 返回 `degraded=True` 的健康检查响应 |

---

## 写文件到 Next.js 项目

`api_generator.py` 提供两个工具函数：

```python
from skills.skill_mock_api_builder.api_generator import (
    build_routes, write_nextjs_pages, write_nextjs_app
)

routes = build_routes(data_models, fake_data)
write_nextjs_pages(routes, out_dir="path/to/nextjs-app")
# 或 App Router (Next.js 13+)
write_nextjs_app(routes, out_dir="path/to/nextjs-app")
```

输出结构示例：

```
pages/api/users/index.ts       # GET (list) + POST (create)
pages/api/users/[id].ts        # GET / PUT / DELETE
pages/api/orders/index.ts
pages/api/orders/[id].ts
pages/api/orders/[id]/items.ts # 子资源（路由数未超阈值时）
```

---

## 测试

```bash
python -m pytest skills/skill-mock-api-builder/test_core.py -v
```

13 个测试覆盖：输入验证、CRUD 路由生成、外键连线、关系推导、复杂度差异、合并策略、placeholder 退化、faker 字段推断等。

---

## 文件清单

| 文件 | 行数 | 角色 |
|---|---|---|
| `__init__.py` | 11 | 导出 `run` + `SkillError` |
| `core.py` | 184 | 编排 / 验证 / 失败处理（≤ 300 行 ✅） |
| `faker_local.py` | 217 | 字段名驱动的假数据生成 |
| `api_generator.py` | 217 | 路由规格 + Pages/App Router 写盘 |
| `test_core.py` | 195 | 13 个单元测试 |
| `README.md` | — | 本文档 |

---

## 限制

- 假数据来自有限词表 + 随机组合，"真实度"低于真正的 Faker.js；如需更真，请接入 `config.openai_api_key` 走 LLM 后处理（已留接口位）
- 路由 body/response 都是 JSON 字符串嵌入到 Next.js handler（in-memory），没有持久化；要持久化请用 SQLite/JSON 文件替换
- 不支持认证 / 分页 query param / 错误码约定 — Demo 用足够，正式产品需补充
- 数据关系推导只看 `xxxId` 字段；多态 / 多对多 关系不会被识别

## 后续改进

- [ ] LLM 后处理（用 `config.openai_api_key` 调 GPT-4o-mini 生成更真实文本）
- [ ] 领域模板（电商 / SaaS / 工具 / 金融 各 5-10 套 dataModel）
- [ ] 假数据"真实度评分"（再用一次 LLM 评估）
- [ ] 支持 SQLite/JSON 文件持久化
