# DemoForge Skill 统一接口规范（D3 实现标准）

> 所有 6 个 Skill 都要遵循这个接口。这是 worker agent 写代码的契约。

---

## 1. 目录结构

每个 Skill 一个目录，结构必须一致：

```
skills/<skill-id>/
├── SKILL.md           ← 已完成（8 字段文档）
├── __init__.py        ← 导出 `run(input_data: dict) -> dict` 主入口
├── core.py            ← Skill 主逻辑（100-300 行）
├── prompts.py         ← LLM prompt 模板（如有）
├── utils.py           ← 工具函数（如有）
├── README.md          ← 开发者文档（用法 + 示例）
└── test_core.py       ← 单元测试（5-10 个测试用例）
```

---

## 2. 统一接口

每个 Skill 必须在 `__init__.py` 暴露 `run` 函数：

```python
# skills/<skill-id>/__init__.py
from .core import run

__all__ = ["run", "SkillError"]

class SkillError(Exception):
    """Skill 失败异常"""
    pass

__version__ = "1.0.0"
```

`core.py` 必须实现 `run` 函数：

```python
# skills/<skill-id>/core.py
from typing import Any
import logging

logger = logging.getLogger(__name__)

def run(input_data: dict, config: dict = None) -> dict:
    """
    Skill 主入口
    
    Args:
        input_data: 符合 SKILL.md 中 "输入 Schema" 的 dict
        config: 可选配置（LLM API key 等）
    
    Returns:
        符合 SKILL.md 中 "输出 Schema" 的 dict
    
    Raises:
        SkillError: 失败时
    """
    config = config or {}
    
    # 1. 验证输入
    if not validate_input(input_data):
        raise SkillError(f"Invalid input: {input_data}")
    
    # 2. 执行主逻辑
    try:
        result = _execute(input_data, config)
    except Exception as e:
        # 3. 失败处理
        return handle_failure(e, input_data, config)
    
    # 4. 返回结果
    return result

def validate_input(input_data: dict) -> bool:
    """验证输入是否符合 Schema（必填字段 + 类型）"""
    ...

def _execute(input_data: dict, config: dict) -> dict:
    """执行主逻辑"""
    ...

def handle_failure(error: Exception, input_data: dict, config: dict) -> dict:
    """失败处理（按 SKILL.md "失败处理" 表）"""
    ...
```

---

## 3. 必须实现的功能

每个 Skill 至少要实现：

1. **`run(input_data, config)`** — 主入口
2. **`validate_input(input_data)`** — 输入验证
3. **`_execute(input_data, config)`** — 主逻辑（核心）
4. **`handle_failure(error, input_data, config)`** — 失败处理
5. **单元测试** — `test_core.py`，5-10 个测试用例

---

## 4. 代码规范

- **Python 3.10+**，用 type hints
- **依赖最小化**：优先用标准库 + `jsonschema`（输入验证）+ `requests`（HTTP）
- **LLM 调用**：用 `openai` SDK（如果需要）；mock 实现（不需要真实 LLM）也可
- **错误处理**：必须 try/except 包裹关键逻辑
- **日志**：用标准 `logging` 模块
- **行数限制**：core.py 不超过 300 行（含 docstring）
- **风格**：PEP 8 + 函数 docstring

---

## 5. Mock LLM 约定

由于 LLM 调用在子 agent 环境可能没有真实 API key，**默认用 mock LLM**：

```python
def _call_llm(prompt: str, config: dict) -> str:
    """Mock LLM 调用（子 agent 阶段默认用 mock）"""
    if config.get("mock_llm", True):
        return _mock_llm_response(prompt)
    else:
        # 真实 LLM 调用（部署时启用）
        from openai import OpenAI
        client = OpenAI(api_key=config["openai_api_key"])
        resp = client.chat.completions.create(
            model=config.get("model", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}]
        )
        return resp.choices[0].message.content

def _mock_llm_response(prompt: str) -> str:
    """Mock 返回——返回合理结构的占位数据"""
    ...
```

mock 实现要尽量真实，能在 demo 中运行（比如返回合理的 JSON、占位图片 URL 等）。

---

## 6. 测试规范

`test_core.py` 必须包含至少 5 个测试：

```python
import pytest
from .core import run, validate_input, handle_failure

def test_valid_input_returns_expected_output():
    """正常输入返回预期输出"""
    ...

def test_missing_required_field_raises_skillerror():
    """缺必填字段抛 SkillError"""
    ...

def test_invalid_type_raises_skillerror():
    """类型错误抛 SkillError"""
    ...

def test_failure_returns_degraded_output():
    """失败时返回降级输出（按 SKILL.md 失败处理表）"""
    ...

def test_mock_llm_returns_structured_data():
    """Mock LLM 返回结构化数据"""
    ...
```

---

## 7. README 模板

每个 Skill 的 README 至少包含：

```markdown
# <Skill Name>

> <一句话描述>

## 用法

```python
from skills.<skill-id> import run

result = run({
    "rawInput": "...",
    ...
})
```

## 示例

（一个完整可运行的示例）

## 配置

（config 字段说明）

## 失败处理

（按 SKILL.md 失败处理表）

## 测试

```bash
python -m pytest skills/<skill-id>/test_core.py
```

## 限制

（已知限制 + 后续改进）
```

---

## 8. 交付清单

每个 Skill 写完后，必须存在：

- [ ] `__init__.py`（导出 run）
- [ ] `core.py`（主逻辑）
- [ ] `prompts.py`（如需要）
- [ ] `utils.py`（如需要）
- [ ] `test_core.py`（5+ 测试）
- [ ] `README.md`（开发者文档）
- [ ] 所有测试通过

---

> DemoForge · Mavis 协作出品 · Apache 2.0
