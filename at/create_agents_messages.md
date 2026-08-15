# AgentTeams Manager 创建消息

AgentTeams 启动后，把下面这一整段消息复制到 `manager` 房间发送一次即可。消息内已经包含 5 个业务 Worker 和 1 个 Team 的完整定义；TeamLeader 由 manager 在创建 Team 时创建为独立 Worker。

发送前请先按 [AGENTTEAMS_RUNBOOK.md](AGENTTEAMS_RUNBOOK.md) 确认 Worker 可访问的工具网关地址，然后把所有 `<MOCK_TOOL_BASE_URL>` 替换为该地址，例如：

```text
http://172.18.0.1:18089
```

统一工具调用协议：

```text
POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/{tool_name}.{function_name}
Content-Type: application/json
```

## 复制到 Manager 的完整创建请求

```text
请为 DemoForge 创建 5 个业务 Worker 和 1 个 Team。创建 Team 时，必须由 manager 创建一个独立 Worker 作为 TeamLeader。以下内容是完整创建脚本，请严格按顺序执行，不要并行创建。

全局创建约束：
1. 所有 Worker 必须使用 qwenpow（copow；安装器或界面中也可能显示为 QwenPaw）运行时创建，并使用 AgentTeams 当前配置的真实 LLM。
2. 必须逐个创建 Worker，禁止并行创建多个 Worker。
3. 业务 Worker 创建顺序必须是：designer -> backend-mock -> frontend -> qa-reviewer -> devops。
4. 每创建完成一个 Worker 后，必须确认该 Worker 创建成功且可以正常运行，再创建下一个 Worker。
5. 创建 demoforge Team 时，必须创建一个新的独立 Worker 作为 TeamLeader，名称必须是 demoforge-leader。
6. 禁止把 designer、backend-mock、frontend、qa-reviewer 或 devops 直接指定为 leader。
7. 必须等 5 个业务 Worker 全部创建完成并确认正常运行后，才允许创建 demoforge Team。
8. Worker 初始化可能拉起容器运行时并写入依赖；并行创建会造成高 I/O 消耗，低规格机器可能因此阻塞，所以不要为了提速而并行执行。
9. 5 个业务 Worker 的 AgentSpec、Skill、工具契约都在本消息中内联，不依赖 Worker 读取宿主机目录中的文件。
10. 所有工具数据都通过 HTTP mock 工具网关获取，基础地址为 <MOCK_TOOL_BASE_URL>。
11. Manager 角色（agents/manager/Agent.md）通过 skill-requirement-interview 在 manager 房间独立处理客户初步口述后再产出 PRD；本 Team 工作流不重复 Manager 步骤。

统一工具调用协议：
POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/{tool_name}.{function_name}
Content-Type: application/json

============================================================
Step 1. 创建 Worker: designer
============================================================

请创建一个名为 designer 的 Worker，作为 DemoForge 的 Designer Agent。

创建要求：
- 运行时必须使用 qwenpow（copow；也可能显示为 QwenPaw）。
- 使用 AgentTeams 当前配置的真实 LLM。
- 不读取宿主机文件路径，以下内容就是完整 AgentSpec。
- 输入来自 Team 房间中的客户需求（已含 PRD 摘要和 scenario_id）。
- 不要求用户运行脚本。
- 需要更多参考设计时，通过 HTTP 工具网关主动查询。

AgentSpec:
name: designer
mission: 把 PRD 翻译成可工程化的设计系统：色彩 token、字体、间距、圆角、阴影、组件清单、页面草图和 Tailwind 配置。
inputs:
- PRD json (pages / userFlows / style / dataMode)
- stylePreference (visualStyle / colorMood / referenceDesigns)
- constraints (maxComponents / mustUseShadcn)
skills:
- skill-design-system-gen: 按 PRD 输出 27 组件清单、Token、4 视觉风格 × 6 颜色 mood。
tool contracts:
- mock_brief.get_scenario: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_brief.get_scenario body {}
- mock_reference.list_styles: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_reference.list_styles body {}
output contract:
{
  "designTokens": {"colors": {"primary": "#..."}, "typography": {...}, "spacing": [...], "radii": [...], "shadows": [...]},
  "componentManifest": [...],
  "pageMockups": ["<url>"],
  "tailwindConfig": {...}
}

完成 designer 创建后，请确认它创建成功且可正常运行，再继续 Step 2。

============================================================
Step 2. 创建 Worker: backend-mock
============================================================

请创建一个名为 backend-mock 的 Worker，作为 DemoForge 的 Backend Mock Agent。

创建要求：
- 同 Step 1 的运行时与确认流程。

AgentSpec:
name: backend-mock
mission: 根据 PRD 的实体模型生成 mock API 路由和 fake 数据，支持外键一致性和 >30 路由合并。
inputs:
- PRD json
- dataModels (name + fields)
- complexity (low/medium/high)
- realism (mock/realistic)
skills:
- skill-mock-api-builder: 字段名驱动 faker，关系自动连线。
tool contracts:
- mock_brief.get_scenario: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_brief.get_scenario body {}
output contract:
{
  "apiRoutes": [{"path": "/api/...", "method": "GET/POST", "sampleResponse": {...}}],
  "fakeData": {"User": [...], "Order": [...], ...}
}

============================================================
Step 3. 创建 Worker: frontend
============================================================

请创建一个名为 frontend 的 Worker，作为 DemoForge 的 Frontend Engineer Agent。

AgentSpec:
name: frontend
mission: 按 Token + 清单 + mock API 生成 React/TSX 页面与组件代码；强制 mockApi 白名单防 LLM 幻觉。
inputs:
- page (name / path / layout)
- designTokens
- componentManifest
- mockApi (endpoints whitelist)
- codeStyle
skills:
- skill-component-implement: 6 组件模板类 + Tailwind inline 注入。
tool contracts:
- mock_reference.list_components: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_reference.list_components body {}
output contract:
{
  "files": [{"path": "app/page.tsx", "content": "..."}],
  "dependencies": ["tailwindcss", ...]
}

============================================================
Step 4. 创建 Worker: qa-reviewer
============================================================

请创建一个名为 qa-reviewer 的 Worker，作为 DemoForge 的 QA Reviewer Agent。

AgentSpec:
name: qa-reviewer
mission: 视觉对比 + 交互验证；三档决策 (P0 阻断 / >20% 失败 / 通过)。
inputs:
- demoUrl
- designRefs (pageMockups)
- pages
- viewports
- interactionFlows
skills:
- skill-visual-diff-review: 64-bit pHash + 真 zlib PNG mock。
tool contracts:
- mock_probe.check_endpoint: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_probe.check_endpoint body {"endpoint": "..."}
- mock_screenshot.capture: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_screenshot.capture body {"url": "..."}
output contract:
{
  "overall": "pass" | "fail" | "warn",
  "visualDiff": [...],
  "interactionResults": [...]
}

============================================================
Step 5. 创建 Worker: devops
============================================================

请创建一个名为 devops 的 Worker，作为 DemoForge 的 DevOps Agent。

AgentSpec:
name: devops
mission: 一键部署到 Vercel（带 Aliyun Edge 回退），生成 URL + QR。
inputs:
- repoUrl
- branch
- framework
- targetPlatform
- envVars
skills:
- skill-deploy-preview: 纯标准库 PNG QR 编码器 + Vercel/Edge 双向回退。
tool contracts:
- mock_repo.commit: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_repo.commit body {"files": [...]}
- mock_ci.run: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_ci.run body {"branch": "..."}
- mock_hosting.deploy: POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/mock_hosting.deploy body {"project": "..."}
output contract:
{
  "previewUrl": "https://<slug>-<hash>.vercel.app",
  "qrCode": "<data-url-png>",
  "deployTime": "30s"
}

============================================================
Step 6. 创建 Team: demoforge
============================================================

请创建名为 demoforge 的 Team。

要求：
- 创建 Team 时，必须创建一个新的独立 Worker 作为 TeamLeader，名称必须是 demoforge-leader。
- 把 designer、backend-mock、frontend、qa-reviewer、devops 这 5 个业务 Worker 加入 Team，作为成员。
- TeamLeader 负责接收 Team 房间中的客户需求，并按顺序调度上述 5 个 Worker。
- 禁止把上述 5 个业务 Worker 指定为 leader。

完成 demoforge Team 创建后，请确认 demoforge-leader 独立存在且与业务 Worker 不重叠。
```

完成后等待 manager 在 Element Web 房间内确认所有 Worker 和 Team 已创建并可正常调度，再进入下一步。
