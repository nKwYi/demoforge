# Contributing to DemoForge

Thanks for your interest in contributing! DemoForge 是一个由 6 Agent × 6 Skill
组成的可扩展 demo 工厂，下面是给贡献者的最短上手指南。

## 开发环境

- Python 3.8+（项目使用 `dict[str, Any]` 字符串别名以兼容 3.8）
- Git
- 可选：Node.js 18+（仅当你想本地预览 `demoforge.html` 时）

## 5 分钟起步

```bash
# 1. 克隆
git clone https://github.com/nKwYi/demoforge.git
cd demoforge

# 2. 跑测试（不需要任何 pip install）
python3 -m pytest

# 3. 跑 10 场景 e2e
python3 e2e_runner.py

# 4. 看产物
ls output/
```

## 添加新项目场景

最常见的贡献方式：往 `scenarios/` 加一个 `<your_industry>.json`，详见
[`docs/HOW_TO_ADD_NEW_PROJECT.md`](docs/HOW_TO_ADD_NEW_PROJECT.md)。30 秒内
e2e_runner.py 会自动发现并验证。

## 添加/修改 Skill

每个 Skill 是 `skills/<skill-name>/` 下的：

- `SKILL.md` — 入口说明（YAML frontmatter + Markdown 正文）
- `__init__.py` — 注册入口，必须导出 `register()` 和 `run(input: dict) -> dict`
- `core.py` — 业务实现，**≤ 300 行**
- 可选：`tokens.py` / `prompts.py` / `templates.py` 等辅助模块

修改后请同步更新对应 `agents/<role>/Agent.md` 中的 Skill 引用，以及
`docs/SKILL_PROMPTS.md`。

## 添加/修改 Agent

每个 Agent 是 `agents/<role>/Agent.md` 一个文件，遵循 [官方
opspilot-zero-demo 参考](https://github.com/alibaba/opspilot-zero-demo)
的 frontmatter 约定。建议用以下模板：

```markdown
---
name: <agent-name>
role: <one-liner>
tools: [<tool1>, <tool2>]
skills: [<skill1>, <skill2>]
---

# <Human-friendly name>

## 职责
...

## 输入
...

## 输出
...

## 行为准则
...
```

## Commit 规范

我们鼓励 [Conventional Commits](https://www.conventionalcommits.org/)：

```
<type>(<scope>): <subject>

<body>

<footer>
```

允许的 `<type>`：`feat` / `fix` / `docs` / `style` / `refactor` / `test` / `chore` / `perf`

`<scope>` 建议：`agents/<name>` / `skills/<name>` / `at` / `tools` /
`scenarios` / `docs` / `e2e` / `html`

## Pull Request 检查清单

- [ ] 通过 `python3 -m pytest`（>= 97% 通过率）
- [ ] 通过 `python3 e2e_runner.py`（10/10 场景跑通）
- [ ] 业务代码不含任何项目专属硬编码（`demoforge` / `figmaflow` / `GOAI` / `FDE`）
- [ ] 新增/修改 Skill 时同步更新对应 `Agent.md` 与 `docs/SKILL_PROMPTS.md`
- [ ] 变更说明写进 `CHANGELOG.md`

## 行为准则

以解决问题为先，对事不对人。Review 时关注：
- 业务代码是否可参数化、可复用
- 错误处理是否覆盖 mock 工具不可达等边界
- 是否保持 zero external Python dependency（pptx 除外）

## 联系方式

- Issue tracker: https://github.com/nKwYi/demoforge/issues
- 比赛: GOAI · Agent Infra 赛道
