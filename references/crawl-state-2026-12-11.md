# 纳博特开放平台知识库爬取报告 — 2026-12-11

## 一、爬虫结果：**上游真实增长 1 篇**，944 → 945

| 项 | 结果 |
|---|---|
| `crawler.py` | **945/945 成功，失败 0**，耗时 **5m08.4s**（11:00:56 → 11:06:05） |
| `index.json` | 945 条 / **3,129,508 bytes** —— 较 12-10 的 3,123,265 **+6,243 bytes** |
| locale | zh=**589**（+1） / en=178 / kr=178 |
| md / raw | 2078 / 2078（各 +1） |
| **网络抓取次数** | **1**（日志 `✓`=1）⇒ **上游确实动了**（不是本地抽取变更） |
| `raw/` 新文件 mtime | **2026-12-11 11:01**（其余全部停在 2026-11-27 11:08） |
| 姊妹 KB | **565**（未变） |

### 新增的那一篇是什么

```
/zh/04.上位机/03.Python/03.示例/03.进阶应用/04.servoJ关节流式控制
标题：使用 servoJ 进行关节流式控制（Python）
md：8,830 B（首次出现 ⇒ raw/ 与 md/ 各新增 1 个文件）
```

内容判读：Python 版 servoJ 关节空间流式跟随接口（7 维目标关节角下发），
含「运行前提」表、`nrc_interface.py` 的 `open_servoJ/close_servoJ/set_servoJ…`
API 清单、安全警告（速度 ≤ 最大 20%、ACS 单位是度不是弧度）与仿真先行建议。

⚠️ **en / kr 尚无对应页**（en/kr 仍是 178，各带 servoJ 的只有 C++ 版 `03.示例/03.进阶应用/03.使用servoJ进行关节控制`）。
⇒ **上游只发了中文版** ⇒ 属**正常的渐进式翻译发布**，不是本站点爬取异常。
⇒ 后续轮次若 en/kr 补上，本地会自动增量抓取（slug 不同 ⇒ 缓存不命中 ⇒ 触发抓取）。

### 判据链（为什么断定是「上游增长」而不是本地抽取变更）

| 判据 | 观测 | 结论 |
|---|---|---|
| crawler 日志 `✓` 行数 | **1** | 有真实网络抓取 ⇒ 上游有变化（§字节跳变来源 ①） |
| `raw/` 最新 mtime | 2026-12-11 11:01 | 同上，**唯一**一个新 raw 文件 |
| docs 数 | 944 → **945** | sidebar 多出一条链接 ⇒ 上游加了页面 |
| locale 分布 | zh 588 → **589**（en/kr 不变） | 新页是 zh-only ⇒ 与内容判读一致 |

⇒ **无需跑 `diagnose_byte_change.py`**（那个脚本是给「docs 数持平但字节不同」用的）。

## 二、验证闭环：全绿

| 检查 | 结果 |
|---|---|
| 端到端 e2e | **12/12 全 200**，0×502（耗时见 §五） |
| 索引卫生 | 零宽 0 / 空标题 0 / 幻影 token 可达 0 / 旧 API 可达 0；空 snippet 34（上游空目录页） |
| 检索链路 | 静默降级(==800)=**0**；短正文 4 条（伺服报警占位页，上游本就 61–71 B） |
| URL → index key 反查 | **94/94** 命中；800 字降级 **0**；no-md lookup **0** |
| 引用链接 | **60/60 全 200**（cjk 池 586），0×404 |
| proxy 健康 | `[OK]` inexbot-open docs=**944**（floor 944，磁盘 945 ⇒ **awaiting 5h auto-reload**，**非故障**）；inexbot docs=565 |
| proxy 环境 | 5 变量 × 3 处（进程 / `/etc` unit / repo unit）sha12 **全部一致** |
| proxy 新鲜度 | **NOT stale**（live source == HEAD `b9def11`）⇒ **不需要 restart** |
| 重载链 | 存活，tid=**2268346**，上次触发 12-11 09:22:53，下次重载 **14:22:53**；内存 944 ≠ 磁盘 945（**正常重载窗口**） |
| 快照索引覆盖率 | **exit 0**（**64/64** 全覆盖，含本轮新增快照） |
| 回归测试 | 快照覆盖率 **5/5**；proxy 健康 floor/target **5/5** —— 均符合预期 |
| 共享 pitfalls | 两库 **IDENTICAL**（sha1 `e027229cb5152`，57 sections）⇒ **无需 cp** |
| 标题重复 | `check_heading_dups.py` **exit 0**（worktree 64 / HEAD 64 / new 0） |

⇒ **全程零 proxy restart**（内容变了但**代码没变**、且判据 1 说「内存落后于磁盘属正常重载窗口」）。

## 三、本轮真实发现

### ① 🔴 §陷阱 44 第二十次复现 —— 上一轮留了 3 处未入库

第 0 步无条件跑 `scripts/check_round_recovery.py` → **exit 1**：

```
 M SKILL.md
 M references/skill-md-char-budget-governance.md
?? references/sibling-perspective-anchor-drift.md
```

上一轮 `Last run` = **`ok`（没被打断）** ⇒ 又一次证明「`Last run=ok` 也不代表工作已入库」。
逐条核验后（内容全部有效：SKILL.md 的「轮次第 0.5 步：量字符预算」段 +
`sibling-perspective-anchor-drift.md` 这份新参考文档 + 瘦身方法论的新增章节）
⇒ **不重写内容**，只 `git add -A` 补做入库。

> ⚠️ 那个 `??` 未跟踪文件正是 §陷阱 44 点名的典型：**`git add -u` 会漏掉它**
> ⇒ 收尾一律 `git add -A`（本轮照做，`git ls-files --others` 已归零）。

### ② ⚠️ SKILL.md 字符预算第 5 次治理：开局仅余 **431 字符**（红线）

`measure_skill_md_chars.py` → **99,569 / 100,000，余量 431** ⇒ 按 §陷阱 53，
任何净增的 patch 都会被 `skill_manage patch` 拒掉 ⇒ **本轮产出可能无法落盘**。

⇒ 先瘦身，再写入。按 `references/skill-md-char-budget-governance.md` §三之二的
**第四类压点**（详情已在 `references/` 里、SKILL.md 只是复述）压掉 4 处：

| # | 压点 | 省 |
|---|---|---|
| 1 | `sdk-api-gotchas.md` 那一大段的逐条枚举 → 归纳式指针 | ~215 |
| 2 | SDK 下载位置段的冗长叙述 → 归纳式指针 | ~90 |
| 3 | 「799 稳态的硬证据」带日期的现场叙述 → 结论 | ~85 |
| 4 | 「该探针字节对比已生效」带日期的现场叙述 → 结论 | ~80 |

⇒ 净省 **~316 字符**，再把 944→945 的数值更新（+若干）⇒ 最终 **99,253，余量 747**。
**判据一字未减**（压掉的全是「某一轮跑成了什么样」的会话细节）。

### ③ ⭐ `check_proxy_health.py` 的 floor **故意不跟着涨** —— 否则制造假红灯

本轮 docs 涨到 945 ⇒ 朴素做法是把 `BASELINES["inexbot-open"]` 从 944 patch 到 945。
**但按 floor+target 语义（本 skill 自 2026-11-27 起的判据），floor 只在
「proxy 内存 == 磁盘」时才可抬** —— 本轮内存仍是 944（下次自动重载 14:22:53）。

若此刻抬到 945：判据 `docs >= floor or docs >= disk` ⇒ `944 >= 945` 假、
`944 >= 945` 假 ⇒ **整个重载窗口（最长 5h）持续 exit 1 报 DIFF**
⇒ 正是 §陷阱 47 的镜像（假阳性生成器），真故障会被淹没。

⇒ **保持 floor = 944**，靠「磁盘 target = 945」覆盖重载窗口 ⇒ 实测输出：
```
[OK  ] inexbot-open   docs= 944  loaded=True  (floor 944)  (disk has 945; awaiting 5h auto-reload)
[OK  ] hermes-skill-proxy healthy; gateway=http://localhost:8642
```
⇒ **exit 0，且判读信息完整**。已在脚本里写明「为什么这一轮不抬 floor」。
回归测试 `test_proxy_health_regression.py` **5/5** 通过（growth-not-reloaded 用例正是这个场景）。

### ④ 📌 en/kr 尚未补译 ⇒ 与「增量爬虫的改名盲区」不同，无需处置

上游加的是**新 URL**（zh 侧新 slug），不是**改名** ⇒ 缓存不命中 ⇒ 正常抓取。
等 en/kr 补上时同理会各自触发抓取 ⇒ **无需任何人为失效缓存的操作**。

## 四、e2e 探针：12/12 全 200

| 查询 | 次数 | HTTP | 耗时 |
|---|---|---|---|
| `C1102 控制器 通讯接口 有哪些` | 4 | 200 ×4 | 46.6 / 65.0 / 51.1 / 79.1 s |
| `冲压工艺 手册 参数设置` | 4 | 200 ×4 | 54.3 / 94.6 / 82.0 / 95.2 s |
| `示教器 操作手册 功能说明` | 4 | 200 ×4 | 77.4 / 142.6 / 84.8 / 116.9 s |

**0×502 / 0×500**；最慢 **142.6s**，**远低于 proxy 上游 timeout（1800s）** ⇒ 非长尾故障。
journal（按当前 PID 2164824 切片，**1808 行**）：`Unknown key`=**0** / HTTP 500=**0** /
502=**0** / Traceback=**0** / HTTP 200=**249**。
⇒ 本轮 e2e **12/12 全 200**。

> ⚠️ **journal 计数必须按进程启动时间切片**（§陷阱 12），
> 且 `--since` 的参数必须是 `date(1)` 产出的单参数 ISO 时间戳
> ——`--since "today 00:00"` 解析失败会让 `grep -c` 恒为 0（§陷阱 57，**假绿灯**）。
> 本轮用 `/tmp/journal_slice_20261211.py` 按 `ps -o lstart=` → `date -d` 转换后切片。

## 五、收尾纪律（§陷阱 44）

顺序：**改 → commit → push → 核验远端 → 写报告**。

新增物清单（本轮报告点名的每一项都必须出现在 `git log` 里）：

- `references/crawl-state-2026-12-11.md`（本文件，新）
- `references/crawl-state-index.md`（新增 12-11 索引行）

收尾核验（**顺序：改 → commit → push → 核验远端 → 写报告**）：

```
git status --short                              → 必须为空
git ls-files --others --exclude-standard         → 必须为空
git merge-base --is-ancestor <commit> refs/remotes/sshcheck/main → 必须 IN remote
```

本轮实际结果：

| commit | 内容 | 入库核验 |
|---|---|---|
| `aeab113` | 12-11 快照 + 12-10 未入库工作的补做入库（7 files / 397 insertions） | **IN remote: YES** |
| `f9c2c08` | trap44 第 20 次复现记录 + SKILL.md 再瘦身（余量 431 → **1,088**） | **IN remote: YES** |

`git status --short` **空**、`git ls-files --others --exclude-standard` **空**。
push 通道：HTTPS + `-c http.version=HTTP/1.1` 一次成功
（socket 探针 443 TLS **3/3**、22 TCP **3/3**）；复核用 `git fetch git@github.com:...` + `merge-base --is-ancestor`
⇒ **不靠 push 的 exit code 判真伪**（§陷阱 38）。
