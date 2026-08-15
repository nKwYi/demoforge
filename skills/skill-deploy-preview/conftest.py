"""
conftest.py (skill-deploy-preview)
==================================

Pytest 在 importlib 模式下,会按物理目录名 ``skill-deploy-preview``
(带连字符)加载本包。但连字符不是合法的 Python 标识符,业务代码
写的是 ``from skills.skill_deploy_preview import run``(下划线)。

解决在 ``__init__.py`` 顶部:用绝对导入 + 把当前模块以 hyphenated 名
加载时也注册到下划线别名。本文件保留为未来 pytest 配置 / 共享 fixture
的占位,目前是 no-op。
"""
