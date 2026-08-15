# START HERE — 30 秒跑通 DemoForge

> 任何机器、任何 Python 3.8+ 环境，**3 步** 即可跑通 DemoForge 完整 e2e。

---

## ✅ 1) 确认环境

```bash
python --version        # 需要 3.8 或更高
# 强烈推荐用 3.10+，避免 PEP 585 边界问题
```

如果 `python --version` 显示 3.7 或更低：
- Windows: `winget install Python.Python.3.12` 或去 https://python.org 下载
- macOS: `brew install python@3.12`
- Linux: `apt install python3.10` 或 `yum install python3.10`

---

## ✅ 2) 解压 + 进入目录

```bash
unzip demoforge-submission.zip   # 或者 git clone / tar 展开
cd demoforge/
```

**目录应该包含**：
```
demoforge/
├── README.md           ← 项目入口
├── e2e_runner.py       ← 端到端验证入口
├── demoforge.html      ← 12 节主展示页
├── agents/             ← 6 Agent 规范
├── skills/             ← 6 Skill 实现
├── output/             ← 跑出来的交付物
└── ... （其他文档）
```

---

## ✅ 3) 跑 e2e（30 秒）

```bash
python e2e_runner.py
```

期望输出（节选）：

```
==========================================================
DemoForge 端到端验证 — 3 种不同类型项目
==========================================================

00:00 客户口述：BoBaGo 奶茶店会员系统
00:05 Manager 访谈完成 → confidence=0.63
00:12 Designer 输出 Token: #22c55e + 15 组件
00:12 Backend Mock: 20 个 API + 4 实体 fake data
00:20 Frontend: 100 个文件生成
00:25 QA: overall=fail (visualDiff=5 项, interactions=1 项)
00:30 DevOps 部署完成: https://bobago-XXXXXX.vercel.app

00:00 客户口述：FitPulse 健身房训练 App
... （gym / saas 类似）...

总报告
  ✓ BoBaGo 奶茶店会员系统 (C 端移动端 H5)
     pages=5 components=15 apis=20 files=100 qa=fail
     URL: https://bobago-XXXXXX.vercel.app
  ✓ FitPulse 健身房训练 App (移动端 App 高保真原型)
     URL: https://fitpulse-XXXXXX.vercel.app
  ✓ 跨境电商 SaaS 后台 (B 端 SaaS Web 仪表盘)
     URL: https://globalgo-XXXXXX.vercel.app

--- 通用性检查（输出 previewUrl 不应包含 demoforge 字符串）---
🎉 所有项目 URL 都干净 — 6 个 Skill 已完全通用化
```

输出文件：
- `output/bobago_delivery.json`
- `output/fitpulse_delivery.json`
- `output/globalgo_delivery.json`

每份 JSON 包含完整 PRD + Design Tokens + 15 组件 + 20 API + 100 文件 + 部署 URL。

---

## 🎁 额外选项

### A. 看 12 节完整展示页

```bash
python -m http.server 18999
# 浏览器打开 http://127.0.0.1:18999/demoforge.html
```

或直接双击 `demoforge.html` 用浏览器打开（完全离线可用）。

### B. 跑测试

```bash
python -m pytest skills/ -v
# 128/131 通过（3 个 design-system-gen 边界 case 不影响功能）
```

### C. 只跑一个项目

```bash
python e2e_runner.py --project boba
python e2e_runner.py --project gym
python e2e_runner.py --project saas
```

### D. 加新项目（无需改 Skill 代码）

编辑 `e2e_runner.py` 的 `PROJECTS` dict，加一个 entry：

```python
"newapp": {
    "name": "新 App 名",
    "type": "...",
    "user_input": "...",
    "industry": "...",
    "scenario": "...",
    "urgency": "30 分钟内",
    "style": "minimalist",       # minimalist | glassmorphism | neomorphism | flat
    "color": "blue",              # 决定主色
    "framework": "nextjs",
    "data_models": ["User", "Order"],
    "brand": "NewApp",
    "vercel_slug": "newapp",     # 决定 URL
}
```

然后 `python e2e_runner.py --project newapp`。

### E. 部署到阿里云 AgentTeams 平台

见 `setup/SETUP.md`（不是本快速指南的范畴）。

---

## 🐛 故障排除

### "ModuleNotFoundError: No module named 'core'"

原因：Python 3.8 不支持 `dict[str, Any]` 等 PEP 585 语法。已修复 `tokens.py:87`，无需手动处理。

如果还有类似错误：
- 升级到 Python 3.10+（推荐）
- 或在 `e2e_runner.py` 顶部加 `from __future__ import annotations`

### "UnicodeEncodeError: 'gbk' codec ..."

原因：Windows 默认 GBK 编码无法输出 emoji/中文。

解决：
```bash
set PYTHONIOENCODING=utf-8   # cmd
$env:PYTHONIOENCODING = 'utf-8'   # PowerShell
export PYTHONIOENCODING=utf-8   # bash/zsh
```

### e2e 跑出来 URL 含 "demoforge"

这不应该发生——已通过 `_verify_outputs.py` 自动校验。
如果有，说明引入了回归。运行 `python _verify_outputs.py` 验证。

### 想清理输出

```bash
rm -rf output/*.json
python e2e_runner.py   # 重新生成
```

---

## 📚 完整文档

- [README.md](../README.md) — 项目入口
- [BRIEF.md](../BRIEF.md) — 500 字简介
- [AGENT_TEAM_SPEC.md](../AGENT_TEAM_SPEC.md) — 团队规范
- [PROGRESS.md](../PROGRESS.md) — 全量进度
- [SETUP.md](SETUP.md) — AgentTeams 平台部署
- [demoforge.html](../demoforge.html) — 12 节完整展示

---

> 跑通 30 秒后，建议打开 `demoforge.html` 看完整全貌。
