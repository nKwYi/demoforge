# GitHub 推送步骤（手动版 — 浏览器已登录，无需 gh CLI）

如果 `gh auth login --web` 在浏览器里卡住，就走这条路 — 最稳。

## 步骤

### 1. 浏览器去 github.com/new 建空仓库

打开 https://github.com/new ，填：

| 字段 | 值 |
|---|---|
| Repository name | `demoforge` |
| Description | `30-min FDE demo factory: 6-Agent + 6-Skill team on AgentTeams` |
| Public / Private | **Public**（比赛要求） |
| Initialize with README | **不要勾**（本地有 README） |
| Add .gitignore | **None**（本地有 .gitignore） |
| Add license | **None**（本地有 LICENSE） |

点 **Create repository**。

### 2. 复制生成的远程地址

会看到类似：

```
https://github.com/nKwYi/demoforge.git
```

### 3. 在 PowerShell 跑（demoforge 根目录）

```powershell
cd "D:\Google download\claude code\agent infra\demoforge"

git remote add origin https://github.com/nKwYi/demoforge.git
git branch -M main
git push -u origin main
```

第一次 push 会弹 GitHub 登录框，浏览器已登录的话会直接过。

### 4. 启用 GitHub Pages

- 进 https://github.com/nKwYi/demoforge/settings/pages
- Source: **Deploy from a branch**
- Branch: **main** / **/(root)**
- Save

等 1-2 分钟，demo 链接：
**https://nKwYi.github.io/demoforge/demoforge.html**

（注意路径含 `demoforge.html`，因为仓库名是 demoforge）

### 5. 提交比赛

| 项 | 值 |
|---|---|
| 作品名称 | DemoForge |
| 代码仓库 | https://github.com/nKwYi/demoforge |
| demo 链接 | https://nKwYi.github.io/demoforge/demoforge.html |
| 作品附件 | `demoforge-submission-20260812-2325.zip`（或最新打的一个） |
