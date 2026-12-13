# 爬取快照 — 2026-12-13

> `inexbot-open` 知识库每日增量爬取快照。上一轮见 `crawl-state-2026-12-12.md`。

## 一、结论（一句话）

**945 稳态**（IDENTICAL，与 12-12 **逐字节相同**；**网络抓取 = 0** ⇒ 上游零变更）；
标准验证序列**全绿**；**零 proxy restart**；e2e 探针 **12/12 全 200**；
**§陷阱 44 第 22 次复现**（上一轮留 3 处未入库，含 1 个未跟踪）。

## 二、本轮核心数据

| 项目 | 值 |
|---|---|
| index.json | **945** 条，**3,129,508 bytes**（与 12-12 逐字节相同，sha256_12 `d8cd1a9a9e86`） |
| locale 分布 | zh=**589** / en=178 / kr=178 |
| md/ 文件 | **2,078**（1,900 locale 前缀 + 178 无前缀死缓存） |
| 网络抓取次数 | **0**（日志 `✓` 计数 = 0；`raw/` 无当日新文件）⇒ **上游零变更** |
| 爬取耗时 | **5:07**（0 抓取，常态区间；11:01:54 → 11:07:01） |
| 爬取结果 | **945 / 945 成功，失败 0** |
| proxy 内存 | inexbot-open **945** / inexbot **565**，与磁盘**一致** |

**三重判据（上游是否真动）**：
① docs 数持平 + **字节数完全相同** ⇒ 真稳态；
② crawler 日志 `✓` 行数 = **0**；
③ `raw/` 最新 mtime 停在 **2026-12-11 11:01**（非今天）⇒ 零真实抓取。

## 三、§陷阱 44 第 **22** 次复现 —— 且本轮修复了一个**假阳性守卫**

上一轮（12-12）`Last run` = **`error: RuntimeError:`**（报告正文写完后被打断），
但 §陷阱 14 的「一律作废」需要修正：**先独立核验磁盘事实，再决定要不要补做**。

本轮第 0 步 `check_round_recovery.py` 检出 **3 处未入库**（含 **1 个未跟踪**）：

```
 M references/shared-proxy-service-pitfalls.md   (+83)   ← 姊妹 KB 12-12 写的「陷阱 60」
 M scripts/check_round_recovery.py                (+58)   ← 守卫修复
?? scripts/test_round_recovery_remote_refs.py             ← 未跟踪的新回归测试
```

### 3.1 逐条核验结论

| 文件 | 判定 | 处置 |
|---|---|---|
| `references/shared-proxy-service-pitfalls.md` | **有效**（姊妹 KB 已自行提交其版本，sha1 `9b2b885d7094` 两库一致 ⇒ **内容等价**，不是孤儿产物） | `git add -A` 补做入库 |
| `scripts/check_round_recovery.py` | **有效但未验证** —— 见 3.2 | 先跑测试再入库 |
| `scripts/test_round_recovery_remote_refs.py` | **新回归测试**，但**首跑 REGRESSION_FAIL 1/4** | 修复测试 + 跑通后才入库 |

> ⚠️ 本轮再次印证 §陷阱 44 的新判据：
> **报告点名的每个新增物都要逐个核验是否已在 `git log` 里**，
> 而不只是核验「主体工作已入库」。
> 12-12 的报告**没有点名**这三处（它自己被 `error:` 打断在报告正文阶段）⇒
> 若只看报告，会以为「无遗留」。

### 3.2 ⭐⭐ 本轮真实发现：**回归测试自身有 bug，守卫也有一个真 bug**

上一轮留下 `test_round_recovery_remote_refs.py`（守卫「远端 ref 判据」的 4 方向回归），
但**它从未被成功跑通**（上一轮在写报告时被 `error:` 打断）。
本轮首跑 ⇒ `REGRESSION_FAIL: 1/4 cases as expected`。

**根因（两个独立的 harness bug，都不是守卫的锅）**：

| # | Bug | 现象 | 修法 |
|---|---|---|---|
| ① | `GIT = ["git", "-c", ...]` 把它传给 `git -C <repo> ...` | git 把 `"git"` 当**子命令** ⇒ 每个 commit 都失败：`git: 'git' is not a git command.` ⇒ 合成仓库**零 commit** ⇒ 4 个用例全挂 | `GIT_CFG = ["-c", "user.email=...", "-c", "user.name=..."]`（去掉多余的 `"git"`） |
| ② | 把守卫脚本 copy 进合成仓库后**没有 `git add`** | 复制出来的守卫成了**未跟踪文件** ⇒ `git status --porcelain` 永远报脏 ⇒ 「必须 exit 0」的用例全挂 | `install_guard()` 里 `git add -A` + commit ⇒ 守卫**被跟踪**，不污染状态 |

> ⚠️ **bug ① 是「守卫脚本的测试工具链」的经典陷阱**：
> `git -C <repo> git -c ...` ⇒ 第二个 `git` 被当成 sub-command。
> **凡是要在合成仓库里造 git 状态，务必先单独验一条「commit 真的成功」**，
> 否则「测试失败」会被误读成「被测逻辑有 bug」（本轮就差点这么判）。

**修复后的结果**：`REGRESSION_OK: 5/5 cases as expected`
（新增第 5 个用例，见 §四）。

### 3.3 ⭐ 顺带修掉的**守卫真 bug**：「没有远端 ref」被误判成「没推上去」

原守卫逻辑：遍历所有远端 tracking ref，若**一个都不含 HEAD** ⇒ `in_remote = False`
⇒ 打印「NOT in the remote」+ **exit 1**。

但**全新 clone / 尚未 fetch 过**的仓库**一个远端 ref 都没有** ⇒
此时 push 状态是**未知（unknown）**，不是「没推」。
⇒ 报告「NOT in the remote」是**假阳性**（§陷阱 47 的又一实例：恒红的守卫），
且 exit 1 会让 cron 每轮都以为「上一轮没入库」。

**修法（三态）**：

| 远端 ref 情况 | `in_remote` | 判定 | 退出码 |
|---|---|---|---|
| 某个 ref 含 HEAD | `True` | 确已推送 | 0 |
| 有 ref 但都不含 HEAD | `False` | **确未推送**（真故障） | 1 |
| **一个 ref 都没有** | `None` | **未知**（不谎报「已推送」，也不谎报失败） | 0 |

输出也相应改成 `HEAD in remote    : unknown` + 「push state UNKNOWN」提示。

> ⭐ **这条的通用价值**：**「未知」≠「否」**。
> 守卫遇到「查不到证据」时，正确输出是**明说未知**，
> 而不是默认落在某个布尔分支上——
> **默认分支的取值决定了守卫是「恒绿」还是「恒红」**。

## 四、守卫与回归测试的修复明细

### 4.1 `scripts/check_round_recovery.py`（守卫本体）

- 远端判定改为**遍历多个 tracking ref**：`sshcheck/main` → `origin/main` → `upstream/main`，
  **取第一个含 HEAD 的**；
- 新增 **unknown 三态**（见 3.3）；
- 输出新增 `matched_ref` / `refs_checked` 字段（`--json` 模式也带上）。

> 背景：`refs/remotes/sshcheck/main` **只**由显式
> `git fetch <ssh-url> main:refs/remotes/sshcheck/main` 刷新；
> 走 HTTPS push（`git push origin main`）更新的是 `origin/main`，
> `sshcheck/main` 留在旧值 ⇒ 12-12 那天守卫在一个**推送已成功**的仓库上误报。

### 4.2 `scripts/test_round_recovery_remote_refs.py`（新增，5 方向回归）

| # | 用例 | 期望 | 实测 |
|---|---|---|---|
| 1 | HEAD 只在 `origin/main`（`sshcheck` 缺失） | exit 0 | ✅ |
| 2 | HEAD 只在 `sshcheck/main` | exit 0 | ✅ |
| 3 | **远端 ref 落后于 HEAD**（真「没推」） | **exit 1** | ✅ |
| 4 | 工作树有未提交改动 | **exit 1** | ✅ |
| 5 | **完全没有远端 tracking ref** | exit 0 且输出 `unknown` | ✅ |

> ⭐ 用例 3 与 5 是本轮新增：**「守卫必须能变红」**与**「未知不等于否」**两条判据
> 都必须有**会 FAIL 的合成样本**支撑（§陷阱 47 / `references/guard-script-verification.md`）。
> 只测「完好样本」= 查不出假绿；只测「损坏样本」= 查不出恒红 ⇒ **两个方向都要跑**。

## 五、标准验证序列（全绿）

| 检查 | 结果 |
|---|---|
| 爬取 | **945/945 成功**，失败 0，耗时 **5:07** |
| 索引状态 | `check_crawl_state.py` ⇒ **IDENTICAL**（945 条 / 3,129,508 bytes，与 12-12 逐字节相同） |
| 索引卫生 | `check_index_hygiene.py` **exit 0** —— 零宽 0 / 空标题 0 / 空 snippet 34（上游空目录页）/ 幻影 token 可达 **0** / 旧 API 可达 **0** |
| 检索链路 | `check_retrieval_chain.py` **exit 0** —— 静默降级(==800) **0**；短正文 4（均为**姊妹库** `0x0008/0x000B/0x0050/0x0051` 上游占位页，本库无） |
| url→index-key | **94/94** 命中；800 字静默降级 **0** |
| token 级一致性 | **PASS** —— 磁盘 945 / 内存 945，不一致 **0**（两库） |
| md 可达性 | inexbot-open **945/945**；inexbot **565/565**，unresolved **0** |
| proxy 健康 | **exit 0** —— inexbot-open **945**（floor 945）/ inexbot **565**（floor 562），均 `loaded=True` |
| 引用链接实网 | **60/60 全 200**，404=0，network err=0 |
| URL 形态 | **DUAL**（两套并存）⇒ **不改代码**，保留 `url_suffix` 兼容层 |
| 快照覆盖率 | **66/66** 全覆盖（exit 0）+ 5 样本回归 **5/5** |
| 共享 pitfalls 结构 | 两库 **PASS**（各 60 sections / 150 sub-headings） |
| 标题重复 | `check_heading_dups.py` **exit 0**（worktree 64 headings = HEAD 64）+ 4 方向回归全绿 |
| e2e 端到端 | **12/12 全 200**，**0×502 / 0×500 / 0×000**，耗时 **41.9–146.7s** |
| journal（按进程切片） | **Unknown key / 500 / 502 / Traceback 全 0** |
| proxy 环境变量 | 5 个变量线上进程 + 两份 unit **逐项 sha12 一致** |
| 线上代码新鲜度 | `check_proxy_staleness.py` **exit 0** —— live == HEAD，**不需 restart** |
| 重载链 | `check_reload_timer.py` **exit 0** —— 定时器 tid=2289390（age 4.70h），**下次重载 11:23:22**，内存/磁盘**同步** |

## 六、e2e 探针细节（按编排铁律在轮次最开始起跑）

- 启动时刻 **11:01:27**（与爬虫同时），日志 `/tmp/e2e-open-2026-12-13.log`（**带 KB 名后缀**，不与姊妹 KB 互相覆盖）；
- 3 条查询 × 4 次 = **12 次**；
- 耗时分布：41.9 / 45.7 / 51.9 / 55.3 / 64.0 / 65.0 / 65.7 / 79.3 / 90.7 / 100.9 / 129.0 / **146.7**s；
- 最慢 146.7s **远低于** proxy 上游 timeout（1800s）⇒ **正常长尾，非故障**
  （判据是「有没有 502/500」，不是「单次耗时长」）。

## 七、收尾（先 commit + push，再写报告）

| 项 | 结果 |
|---|---|
| commit | **`0a6dfce`**（ASCII message）—— `fix(guard): check all remote-tracking refs in round-0 recovery script; add 5-case regression test` |
| push | **HTTPS + `http.version=HTTP/1.1`**，`e3b4100..0a6dfce` **一次成功**（通道探针 443 = 3/3 OK、22 = 3/3 OK ⇒ 走 HTTPS） |
| 远端复核 | `merge-base --is-ancestor` ⇒ **ANCESTOR=YES**；**HEAD == origin/main == `0a6dfce`** |
| 工作树 | `git status --short` **空**；`git ls-files --others --exclude-standard` **空** |
| 共享文件 | `shared-proxy-service-pitfalls.md` 两库 sha1 **一致**（`9b2b885d7094`，60 sections） |

> ⚠️ **本轮 §陷阱 44 的具体动作**（不是「写报告时顺手」）：
> ① 第 0 步无条件跑 `check_round_recovery.py`；
> ② 逐条读 3 处未入库的 diff，**判定有效性**（本轮发现姊妹文件是**等价版本**而非孤儿产物）；
> ③ **发现回归测试首跑 FAIL ⇒ 先修测试、再跑通、才入库**（脚本没被成功执行过 = 未验证）；
> ④ `git add -A`（**不是 `git add -u`** —— 后者会漏掉那个未跟踪文件）；
> ⑤ commit → push → 远端复核 → **然后才写这份快照**。

## 八、遗留

**本库无遗留。** 姊妹库 `inexbot` 侧本轮同样在跑（crawler + 自己的 e2e 探针，
日志 `/tmp/crawler-2026-12-13.log` / `/tmp/e2e-inexbot-2026-12-13.log`），
两边**全程零 proxy restart** ⇒ 互不打断。
