# 清理旧的 10 Agent 指南

> 在注册 6 个 DemoForge agent 之前，先清理旧的 10 agent（5 figmaflow + 5 opspilot），避免冲突。

---

## 旧的 10 Agent 列表

| # | Agent | 来源 | 清理优先级 |
|---|---|---|---|
| 1 | designparser | figmaflow | 高 |
| 2 | styleextractor | figmaflow | 高 |
| 3 | layoutengine | figmaflow | 高 |
| 4 | componentmapper | figmaflow | 高 |
| 5 | codegenerator | figmaflow | 高 |
| 6 | assetmanager | figmaflow | 高 |
| 7 | qualityassurance | figmaflow | 高 |
| 8 | docwriter | figmaflow | 高 |
| 9 | alert-intake | opspilot | 中 |
| 10 | rca-analyst | opspilot | 中 |
| 11 | remediation-planner | opspilot | 中 |
| 12 | recovery-verifier | opspilot | 中 |
| 13 | opspilot-zero-demo-leader | opspilot | 中 |

（合计 13 个旧 agent，6 opspilot 相关 + 7 figmaflow 相关 + 1 manager 复用）

---

## 清理方式（按推荐顺序）

### 方式 1：Manager 房间发送清理指令（推荐）

在 Manager 房间发送：

```
@manager

请下线以下 13 个旧 agent（不再使用）：

1. designparser
2. styleextractor
3. layoutengine
4. componentmapper
5. codegenerator
6. assetmanager
7. qualityassurance
8. docwriter
9. alert-intake
10. rca-analyst
11. remediation-planner
12. recovery-verifier
13. opspilot-zero-demo-leader

操作步骤：
1. 停止接受新任务
2. 等待进行中任务完成
3. 注销 Matrix 房间
4. 清理 minio 里的 agent 目录
5. 报告清理结果

完成后请确认 13 个 agent 状态为 offline。
```

### 方式 2：直接清 minio volume（破坏性，需先备份）

⚠️ 必须先备份（见 `SETUP.md` Step 1）

```bash
# 备份
docker exec agentteams-controller bash -c 'cp -r /root/agentteams-fs/agents /tmp/agents-backup'

# 清理
docker exec agentteams-controller bash -c '
  cd /root/agentteams-fs/agents
  for d in designparser styleextractor layoutengine componentmapper codegenerator assetmanager qualityassurance docwriter alert-intake rca-analyst remediation-planner recovery-verifier opspilot-zero-demo-leader; do
    rm -rf "$d" && echo "  ✓ $d removed"
  done
'
```

清理后必须**重启 Manager 容器**让新配置生效：

```bash
docker restart agentteams-manager
```

### 方式 3：仅停用容器，不删 agent 配置（最保守）

```bash
# 停 figmaflow 5 worker
docker stop agentteams-worker-designparser \
           agentteams-worker-assetmanager \
           agentteams-worker-layoutengine \
           agentteams-worker-qualityassurance \
           agentteams-worker-docwriter

# opspilot 5 worker 已 Exited，无需处理
```

这种方式旧 agent 配置还在 minio 里，但 worker 容器不在线，Manager 不会派单给他们。

---

## 推荐方案

**先用方式 3（保守），再走方式 1（清理指令）**。

理由：
- 方式 3 立即生效（旧 worker 收不到任务）
- 方式 1 通过 Manager 房间操作，有审计日志
- 万一清理出问题，方式 3 已经兜底

---

## 清理后验证

- [ ] Manager 房间 13 个旧 agent 状态显示 offline
- [ ] execution-room 房间只剩 Manager
- [ ] `docker ps` 没有 figmaflow worker 容器（或已 Exited）
- [ ] minio volume 备份完整（`/tmp/agents-backup`）

---

## 下一步

清理完成后，执行 `create_demoforge_team.md` 注册 6 个新 agent。

---

> DemoForge · Mavis 协作出品 · Apache 2.0
