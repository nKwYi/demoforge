# 使用 AgentTeams 运行 DemoForge

这份手册面向第一次试运行 DemoForge demo 的参赛者。运行机器可以是本地 Mac、Linux 服务器或云主机；mock 工具网关和 AgentTeams 都部署在同一台机器上。

核心流程：

1. 启动 HTTP mock 工具网关。
2. 安装 AgentTeams，并按安装器引导完成 LLM 配置。
3. 找到 Docker Worker 可访问的工具网关地址。
4. 在 `manager` 房间创建 5 个业务 Worker，并在创建 Team 时生成独立 TeamLeader Worker。
5. 在 Matrix 会话列表中进入名称以 `Team` 开头的 Team 房间，通过 `@<team_leader_name>` 分别发送客户需求。

## 1. 准备运行机器

需要：

- Docker 或兼容运行时。
- Python 3.8+。
- 一个 AgentTeams 可使用的 LLM API Key。

检查：

```bash
python3 --version
docker --version
```

如果没有 Docker，按系统查看官方安装文档：https://docs.docker.com/engine/install/

## 2. 启动 HTTP mock 工具网关

```bash
cd <DEMO_DIR>
python3 tools/mock_tool_server.py --host 0.0.0.0 --port 18089
```

该网关会根据 `scenario_id` 返回对应客户口述、参考设计、mock API 数据、截图等信息。
健康检查：

```bash
curl http://127.0.0.1:18089/health
curl http://127.0.0.1:18089/scenarios
```

## 3. 安装 AgentTeams

```bash
bash <(curl -sSL https://higress.ai/hiclaw/install.sh)
```

按安装器引导完成 LLM/API Key/端口/运行时配置。

## 4. 找到 Docker 容器访问工具网关的地址

```bash
docker inspect -f '{{range .NetworkSettings.Networks}}{{println .Gateway}}{{end}}' hiclaw-manager
docker exec -it hiclaw-manager curl http://<GATEWAY_IP>:18089/health
```

如果 manager 容器名不是 `hiclaw-manager`，按上面 `docker ps` 找到实际容器名。

## 5. 在 manager 房间创建 5 个业务 Worker

把 `at/create_agents_messages.md` 里的 `<MOCK_TOOL_BASE_URL>` 替换成 `http://<GATEWAY_IP>:18089` 后，将完整创建请求复制给 `manager`。创建请求已要求所有 Worker 使用 `qwenpow`（`copow`/`QwenPaw`）运行时，并由 `manager` 严格串行创建 5 个业务 Worker（designer -> backend-mock -> frontend -> qa-reviewer -> devops）；创建 Team 时再生成独立 TeamLeader Worker `demoforge-leader`。

## 6. 在 Team 房间发送客户需求

在 Element Web/Matrix 会话列表中找到名称以 `Team` 开头、对应 `demoforge` 的 Team 房间。进入房间后，在输入框先 `@<team_leader_name>` 选中带 leader 名字的成员，再把 `at/run_demo_task_message.md` 中的第一条客户需求复制到这条 @ 消息里发送；等 URL 输出完成后，再用同样方式发送第二条。**需求不要发给 `manager`**。

## 7. 验证产出

每个 demo 完成后 TeamLeader 会输出：

```text
=== DemoForge delivery ===
PRD: 5 pages, 4 entities
Design Tokens: primary=#22c55e, 12 typography scales
Components: 15
Mock API: 20 routes
Files: 100
URL: https://bobago-XXXXXX.vercel.app
QR: <data-url-png>
```

也可以在 `output/<slug>_delivery.json` 看到结构化交付包（通过 `e2e_runner.py --project boba` 离线生成同款交付物用于评审）。

## 后续替换点

| 当前内容 | 后续替换方向 |
| --- | --- |
| HTTP mock 工具网关 | 真实 MCP Server 或 Higress MCP 代理 |
| `scenarios/*.json` | 真实客户历史需求、参考设计、mock 数据库 |
| 5 个业务 Worker 的内联 AgentSpec/Skill | Nacos AI Registry 中的 Prompt、Skill、AgentSpec、AgentTeam Spec |
| `skills/*/SKILL.md` 评审材料 | 发布到 Nacos AI Registry 或 AgentTeams Skill Registry，由 Worker 按版本/标签动态加载 |
