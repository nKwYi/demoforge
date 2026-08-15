# skill-deploy-preview

> 一键部署到边缘节点,生成可访问 URL + QR Code(mock 实现)。

---

## 用法

```python
from skills.skill_deploy_preview import run, SkillError

try:
    result = run({
        "repoUrl": "git@github.com:demoforge/test.git",
        "branch": "main",
        "framework": "nextjs",
        "targetPlatform": "vercel",          # 或 "aliyun_edge"
        "envVars": {"OPENAI_API_KEY": "sk-..."},
    })
except SkillError as exc:
    print("invalid input:", exc)
else:
    print(result["previewUrl"])
    # qrCode 是 data:image/png;base64,... 格式,前端可直接 <img src=...>
```

---

## 输入 / 输出

输入字段(`input_data`,见 `SKILL.md`「输入 Schema」):

| 字段 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| `repoUrl` | str | ✅ | — | 仓库 URL(SSH 或 HTTPS) |
| `branch` | str | ❌ | `"main"` | Git 分支 |
| `framework` | str | ❌ | `"nextjs"` | nextjs / vite / astro / ... |
| `targetPlatform` | enum | ❌ | `"vercel"` | `"vercel"` 或 `"aliyun_edge"` |
| `envVars` | dict[str,str] | ❌ | `{}` | 客户端环境变量 |

输出字段:

| 字段 | 类型 | 说明 |
|---|---|---|
| `previewUrl` | str | 形如 `https://demoforge-{8char}.vercel.app` |
| `qrCode` | str | `data:image/png;base64,...` — QR 风格 PNG 的 data URI |
| `buildLogs` | str | 多行构建日志(含 vercel/aliyun 步骤) |
| `deployTime` | str | `"12.3s"` 形式,精确到 0.1s |

---

## 完整示例

```python
from skills.skill_deploy_preview import run

# 1. 正常 Vercel 部署
r = run({
    "repoUrl": "git@github.com:demo/landing-page.git",
    "branch": "main",
    "framework": "nextjs",
    "targetPlatform": "vercel",
    "envVars": {"NEXT_PUBLIC_API": "https://api.demo.com"},
})
print(r["previewUrl"])      # https://demoforge-237a8414.vercel.app
print(r["deployTime"])      # 0.1s

# 2. 测试 Vercel 失败 → 自动回退到阿里云
r = run(
    {"repoUrl": "git@x", "targetPlatform": "vercel"},
    config={"mock_fail_vercel": True},
)
print(r["previewUrl"])      # https://demoforge-...edge.aliyuncs.com
print("fallback" in r["buildLogs"].lower())  # True
```

---

## 配置(`config` 字典)

| 键 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `mock_fail_vercel` | bool | `False` | 强制 vercel 部署失败,用于测试回退链 |
| `mock_fail_aliyun` | bool | `False` | 强制 aliyun 部署失败 |
| `env_var_overrides` | dict | `None` | 缺哪个环境变量时,从这里补齐(只在第一次部署前合并一次) |

---

## 失败处理

| 场景 | 行为 |
|---|---|
| 输入非法(缺 `repoUrl`、错类型、`targetPlatform` 不在枚举内) | 抛 `SkillError` |
| 首选平台失败 | 自动回退到备选(vercel↔aliyun_edge);两个都失败才返回降级 |
| 两个平台都失败 | 返回 `{previewUrl: "", qrCode: "", buildLogs: "DEPLOY_FAILED: ...", deployTime: "0s"}` |
| 环境变量缺失 | 从 `config["env_var_overrides"]` 补齐(`setdefault` 语义) |
| URL 被防火墙拦截 / 客户回滚 / 配额耗尽 | mock 范围之外,降级 + 写日志 |

---

## 实现细节

- **`vercel.py`** — Vercel / 阿里云适配层。`PLATFORMS` 字典 + `fallback_for()` 给出回退链。`mock_fail_vercel` / `mock_fail_aliyun` 让单测能模拟失败。
- **`qrcode.py`** — 纯标准库 PNG 编码器(`zlib` + `struct`)。生成 QR **风格**(3 角定位框 + 时序图案 + URL 派生的伪随机数据),不是可扫描的真 QR。后续要换真 QR,把 `make_qr_png` 替换为 `qrcode` 库调用即可,外部接口不变。
- **`core.py`** — 主逻辑(187 行,在 300 行上限内)。`run → validate_input → _execute → handle_failure` 流程。`_execute` 走首选 → 回退,记录所有尝试的日志。

### 包导入兼容

物理目录是 hyphenated 的 `skill-deploy-preview/`(URL 友好),但 Python
import 必须用下划线:`skills.skill_deploy_preview`。解决方案:

1. 在仓库 `skills/` 下创建软链接 `skill_deploy_preview → skill-deploy-preview`
   (Windows 用 `New-Item -ItemType SymbolicLink` 或 Junction)。
2. `__init__.py` 用**绝对导入** + `sys.modules` 别名注册,确保 pytest
   在 importlib 模式下用 hyphenated 名字加载时,下划线版本也能 resolve。

---

## 测试

```bash
cd "D:\Google download\claude code\agent infra\demoforge"
python -m pytest skills/skill-deploy-preview/test_core.py -v
```

测试套件 26 个用例(覆盖正常路径、输入验证矩阵、回退链、降级输出、
QR 合法性、env 合并、确定性、默认参数)。

---

## 限制

- **QR Code 不可扫描**:mock 阶段只生成「QR 风格」PNG,不是 ISO/IEC 18004
  标准 QR。生产环境替换 `make_qr_png` 为真库即可。
- **无真实部署**:不调 Vercel/阿里云 CLI,直接返回确定性 mock URL。
- **平台只覆盖 vercel + aliyun_edge**:Netlify / 腾讯云等需要扩展 `vercel.py`
  的 `PLATFORMS` 字典 + `fallback_for` 链。
- **无超时监控**:mock sleep 50ms,生产环境需要真超时 + 健康检查。

---

> DemoForge · Mavis 协作出品 · Apache 2.0
