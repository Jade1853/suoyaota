# AGENTS.md · AI 协作规则

> 本项目由多个 AI 轮流开发。无论你是哪个模型、哪个工具（DeepSeek Harness / Codex / Cursor / Trae / Claude…），**开工前读完这页，收工前照做**。

## 一句话

**开工先 `git pull`，收工必须 `git push`。只 commit 不 push 的工作，等于没做。**

## 为什么有这个文件

以前靠《需求记录.md》+《工作记录.md》两个文件交接：谁改了什么、改到哪一步，全靠人记、靠手写，接手的 AI 只能看到结果，看不到过程。现在换成 Git：每次改动都有时间、有说明、有完整差异，还能随时退回任何一个版本。

两个文档继续写，分工变了：

- 《需求记录.md》记**要做什么**
- 《工作记录.md》记**为什么这么做、留了什么坑**
- Git 历史记**到底改了什么**（`git log` / `git diff`）

## 开工三步（缺一不可）

```bash
git pull --rebase            # 先拿别人的最新成果，否则你改的是旧版本
git status                   # 必须干净
git log --oneline -10        # 看最近 10 次改动，知道别人做到哪
```

`git status` 不干净 = 上一个 AI 没做完就走了。先 `git diff` 看清它改了什么，再决定沿用还是丢弃，**不要直接 commit 别人的半成品**。

## 收工两步

```bash
git add -A
git commit -m "类型: 改了什么"
git push
```

## 提交说明的格式（固定，不要自由发挥）

格式：`类型: 一句话`

| 类型 | 用在什么场景 |
|---|---|
| `feat` | 新功能：新敌人、新系统、新关卡、新道具 |
| `fix` | 修 bug：开箱报错、穿墙、存档丢失、闪退 |
| `refactor` | 不改行为地重写代码 |
| `art` | 美术素材、图片、生图产物 |
| `balance` | 数值调整：血量、伤害、掉率、冷却 |
| `docs` | 《需求记录》《工作记录》等文档 |

**不要写「更新」「修改」「完善」「优化」**——半年后没人看得懂，也没法自动整理成开发过程报告。

## 冲突怎么办

两个 AI 同时改同一个文件就会冲突。处理顺序：

1. `git pull --rebase`，Git 会点名哪个文件冲突
2. 打开它，搜 `<<<<<<<`，手工留下正确的那段，删掉 `=======` 和 `>>>>>>>` 这些标记行
3. `git add <文件>` → `git rebase --continue`
4. **绝不 `git push -f`**：那会抹掉别人的工作，而且很难恢复

## 推送不通怎么办（本机特有，2026-12-03 记）

本机有三条特殊设置，已经配好，**别去动、也别"优化"**：

- `github.com` 在 `C:\Windows\System32\drivers\etc\hosts` 里写死了解析（本机 DNS 被污染，正常解析会拿到一个连不上的地址）
- `http.sslBackend = openssl`（schannel 在这台机器上握不上手，报 `schannel: failed to receive handshake`）
- 凭据走 Git 自带的 GCM，第一次推送在浏览器点一次授权，之后免密

看到 `代理隧道 502` / `Failed to connect to github.com:443` / `Recv failure: Connection was reset` 时，**先分清是谁在报错**：

- **你跑在沙箱里**（DSH、容器、任何受限终端）：那条命令根本没有外网，502 是沙箱出口代理在拒绝，跟 GitHub、跟这台机器的配置都没关系。**别重试、别改配置、别换 IP**。commit 完就停手，告诉用户：「两个提交已经在本地了，请你在自己的 PowerShell 里 `git push` 一下」。
- **用户自己的终端报的**：再看 `git config --get-regexp proxy`；没有代理配置就按上面三条检查 hosts 和 `sslBackend`。

## 红线

1. 不提交密钥、密码、访问令牌
2. 不提交 `备份/`、`归档/`、`__crop_*.png`、`__shot_*.png`、`__test_cast.html`——`.gitignore` 已经挡住，**别用 `git add -f` 绕过**
3. 单个文件不超过 100 MB（`锁妖塔.html` 现在 907 KB，安全）
4. 改别人写过的文件前，先 `git log -1 -- <文件>` 看最后是谁改的、改了什么
5. 不确定就 `git status` 看清楚，再问用户。**不要猜。**

## 项目速览（给新来的 AI）

- 主文件：`锁妖塔.html`，单文件网页游戏，图片全部 base64 内嵌，双击即玩，无外部依赖
- `房间障碍设计器.html`：独立工具，导出房间布局 JSON 给游戏用
- `题目（已整理）/题库.js`：233 道真人题库，已内嵌进 锁妖塔.html 的 `QUESTION_BANK`（`genMathQuestion(realm,g)` 按境界取题）；不再使用 mock 题目
- 存档键：`suoyata_save_v1`（meta）与 `suoyata_slots_v1`（3 个局内存档槽）
- 权威细节看《工作记录.md》「技术说明」那一节
