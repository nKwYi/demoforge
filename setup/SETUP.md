# DemoForge · AgentTeams 部署总指南（D2 后半 + D3-D5）

> 把 `agents/` 和 `skills/` 目录里的规范落到 AgentTeams 控制器上。**不直接改 controller 容器文件系统**——通过 Manager 房间的"创建消息"注册 6 个新 agent，旧的 10 个 agent 自然被淘汰。

---

## 前置条件

- ✅ AgentTeams 控制器已启动（验证：`docker ps` 看 `agentteams-controller` Up）
- ✅ Manager 容器已启动（验证：`docker ps` 看 `agentteams-manager` Up）
- ✅ Manager Web UI 可访问（`http://127.0.0.1:18888`）
- ✅ Element Web 可访问（`http://127.0.0.1:18088`）
- ✅ LLM API Key 已配置（Manager 容器的 `openclaw.json`）

---

## 执行步骤

### Step 1：备份当前 minio volume 状态

```bash
# 在 manager 容器内备份所有 agent 配置
docker exec agentteams-manager bash -c 'mkdir -p /tmp/agent-backup-$(date +%Y%m%d) && cp -r /root/agentteams-fs/agents /tmp/agent-backup-$(date +%Y%m%d)/' 2>&1
```

如果失败说明 minio 目录在 controller 上，需要从 controller 备份：

```bash
docker exec agentteams-controller bash -c 'cp -r /root/agentteams-fs/agents /tmp/agent-backup'
```

### Step 2：清理旧的 10 个 agent 目录

⚠️ **这一步是破坏性的**——执行前确保 Step 1 备份完成。

在 AgentTeams Manager Web UI（`http://127.0.0.1:18888`）上：
1. 进入 Manager 房间
2. 发送 `cleanup_old_agents.md` 里的清理指令
3. 等待 Manager 确认 10 个旧 agent 已下线

或在 controller 容器内手动清理：

```bash
docker exec agentteams-controller bash -c 'rm -rf /root/agentteams-fs/agents/{designparser,styleextractor,layoutengine,componentmapper,codegenerator,assetmanager,qualityassurance,docwriter,alert-intake,rca-analyst,remediation-planner,recovery-verifier,opspilot-zero-demo-leader}'
```

### Step 3：注册 6 个 DemoForge agent

在 Manager 房间发送 `create_demoforge_team.md` 里准备好的创建消息。

发送后 Manager 会按顺序创建：
1. `manager`（已存在，会被重新配置）
2. `designer`（新）
3. `frontend`（新）
4. `backend-mock`（新）
5. `qa-reviewer`（新）
6. `devops`（新）

每个 agent 的配置：
- LLM 模型（推荐 Claude Sonnet 4 / GPT-4o）
- Skills（每个 agent 绑定一个核心 Skill）
- 上下游（依赖关系）
- Matrix 房间（execution-room / customer-room / qa-room）

### Step 4：验证 6 agent 健康

```bash
# 等 30 秒后查 agent 状态
sleep 30
docker exec agentteams-manager bash -c 'curl -sS http://127.0.0.1:18799/api/agents | head -100'
```

或在 Element Web（`http://127.0.0.1:18088`）的 Manager 房间看：
- 6 个 DemoForge agent 应该都显示 Online
- 旧 10 个 agent 应该都不在

### Step 5：端到端测试

在 execution-room 发送 `run_demo_scenario.md` 里的客户口述需求。

预期 30 分钟内：
- Manager 访谈 → PRD.json
- Designer / Backend / DevOps 并行启动
- Frontend 启动
- QA 验证
- DevOps 部署
- URL 输出

---

## 故障排除

### Manager 收不到创建消息
- 检查 Manager Web UI 房间状态
- 检查 Matrix 协议连通性（`http://127.0.0.1:18080`）

### Agent 创建后不在线
- 检查 LLM API Key 配额
- 检查 worker 容器资源（`docker stats`）
- 查看 Manager 日志：`docker logs agentteams-manager`

### 30 分钟跑不完
- 检查 Worker LLM 性能（换 GPT-4o-mini 跑得更快）
- 降低页面数量（5 页 → 3 页）
- 简化 Design Token（玻璃拟态 → 扁平）

---

## 下一步

D2 后半完成后，进入 D3：
- 30 分钟现场 Demo 视频录制（3 分钟）
- PPT 大纲（≤ 20 页）
- 时序图 + 架构图

D4：
- PPT 完稿（PDF + PPTX 双格式）
- 8 分钟路演脚本
- Q&A 弹药库（10+ 题预判）

D5（8/16）：
- 提交三件套：简介 + PPT + 仓库
- 进答疑社群
- 截图保存提交回执

---

> DemoForge · Mavis 协作出品 · Apache 2.0
