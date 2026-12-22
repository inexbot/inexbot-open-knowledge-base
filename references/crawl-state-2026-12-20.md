# 2026-12-20 爬取快照 —— inexbot-open 开放平台知识库

## 一、结论（速览）

**945 稳态，IDENTICAL（与 12-19 逐字节相同）** ⇒ **上游零变更**。

| 项 | 值 |
|---|---|
| index.json | **945 entries / 3,129,508 bytes** |
| sha256(前 12 位) | `d8cd1a9a9e86`（**与 12-13 … 12-19 一致 ⇒ 连续第 8 轮**） |
| locale 分布 | zh=589 / en=178 / kr=178 |
| 网络抓取次数 | **0**（日志 `✓` = 0） |
| md 重写 / raw 重写 | **0 / 0** |
| `raw/` 最新 mtime | **2026-12-11 11:01**（非今天 ⇒ 上游确实没动） |
| 爬取耗时 | **5:06.8**（0 抓取，常态区间 4:56–5:32） |
| crawler 成功 | **945 / 945** |
| proxy restart | **0 次**（全程未重启） |

---

## 二、稳态判据（三重判据，全部成立）

1. **docs 数 + 字节数双持平** —— `check_crawl_state.py` 判定 `IDENTICAL`
   （上次 945 docs / 3,129,508 bytes @ 2026-12-19 11:05:49 → 本次同尺寸 @ 11:05:46）。
2. **日志 `✓` 行数 = 0** ⇒ **零网络请求**，全缓存命中 ⇒ 上游不可能变。
3. **`raw/` 最新 mtime 停在 2026-12-11 11:01**（不是今天）⇒ 上游确实没动。

> 📌 与 12-11 那轮的**真实上游增长**（`✓`=1、`raw/` mtime = 当天、字节 +6,243）形成对照，
> 证明本次「字节持平」不是本地抽取变更造成的假象。

---

## 三、标准验证序列（全部 exit 0）

| 步 | 检查 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1**（检出 5 处未入库 ⇒ 见 §五） |
| 0.5 | `measure_skill_md_chars.py` | 开局 **99,844 字符 / 余量 156**（红线）⇒ 先瘦身 |
| 1 | `check_crawl_state.py` | `IDENTICAL` / 945 / 3,129,508 bytes |
| 2 | `check_index_hygiene.py` | 零宽 **0** / 空标题 **0** / 空 snippet 34（上游空目录页）/ 幻影 token 可达 **0** / 旧 API 可达 **0** |
| 2b | `check_duplicate_blocks.py` | 全 OK + 回归 `REGRESSION_OK`（4 样本） |
| 2c | `check_mass_deletion.py` / `check_skill_md_integrity.py` | PASS（+0/−0 行）/ 四问全过 |
| 3 | `check_retrieval_chain.py` | 静默降级（==800）**0**；短正文 4（姊妹库 4 个一行伺服报警占位页） |
| 4 | `check_proxy_health.py` | inexbot-open 945 / inexbot 565，`loaded=True` |
| 6 | `check_proxy_env.py --units` | 5 变量 ×（线上 environ / 代码默认 / `/etc` unit / repo unit）**sha12 逐项一致** |
| 6b | `check_url_to_index_key.py` | **94/94** 命中；800 字静默降级 **0** |
| 6c | `check_citation_links.py` | **60/60 全 200**，404 = 0，网络错误 = 0（cjk pool 587） |
| 6d | `check_url_forms.py --kb inexbot-open` | `VERDICT: DUAL` ⇒ **不改代码**，保留 `url_suffix` 兼容层 |
| 6e | `check_snapshot_index_coverage.py` | **73/73** 全覆盖 + 回归 `REGRESSION_OK`（5 样本） |
| 7 | `check_proxy_staleness.py` | `live == HEAD`（`b9def11`）⇒ **不需要 restart** |
| 8 | `check_reload_timer.py` | 重载链存活；内存/磁盘 **945 == 945** 同步；下次重载 **13:25:07** |
| — | `check_md_reachability.py` | **945/945 + 565/565** 全部可达（走 proxy `_md_slug_candidates()`） |
| — | `check_token_consistency.py` | 两库 **0 处** token 级不一致（磁盘 945/565 == 内存 945/565） |
| — | `check_heading_dups.py --repo .` | `new: 1`（12-19 新增节）、无重复标题 |
| — | `diff_shared_pitfalls.py` | 两库 **IDENTICAL**（sha1 `f0740c0e2dd1`，62 sections）⇒ **无需同步** |
| — | journal 按进程切片（pid 2164824，12-03 11:20:45 起） | **Unknown key / 500 / 502 / 503 / RELOAD FAILED / Traceback 全 0**；HTTP 200 = 534 / 404 = 136（**全是外部扫描器**） |

---

## 四、端到端请求探针（e2e）

**12/12 全 200**，耗时 **49.1 – 176.5s**，**0×502 / 0×500 / 0×000**。

| 查询 | 4 次耗时（s） |
|---|---|
| C1102 控制器 通讯接口 有哪些 | 49.1 / 65.0 / 59.1 / 58.4 |
| 冲压工艺 手册 参数设置 | 70.3 / 71.3 / 51.0 / 64.4 |
| 示教器 操作手册 功能说明 | 61.4 / 80.1 / 176.5 / 71.6 |

> 最慢 176.5s 远低于 proxy 上游 1800s ⇒ **正常长尾，非故障**（判据是「有没有 502/500」，不是单次耗时）。
> ⭐ 探针按**编排铁律在轮次最开始**起跑（11:00:43，与爬虫同时）⇒ **未撞工具调用上限**。
> 日志：`/tmp/e2e-open-2026-12-20.log`（**带 KB 名后缀**，与姊妹库不互相覆盖，§陷阱 42）。

---

## 五、🔴 §陷阱 44 第 26 次复现 —— 上一轮 `Last run` = `ok` 却仍留 5 处未入库

**第 0 步检出**（`check_round_recovery.py` → exit 1）：

```
 M SKILL.md
 M scripts/measure_skill_md_chars.py
?? references/snapshot-numeric-discipline.md
?? scripts/verify_curator_pass.py
 M references/.index-snapshot.json     ← 良性（每轮刷新）
```

⇒ 上一轮（12-19）的 `Last run` 是 **`ok`（根本没被打断）**，
却仍留下 **4 处真未入库**（+1 良性快照）⇒ **第 26 次复现**，
**再次实证「`ok` 不代表已入库，只有 `git status` 能定性」**。

**处置（逐条读 diff 判定有效性 ⇒ 不重写）**：

| 新增物 | 核验 | 结论 |
|---|---|---|
| `references/snapshot-numeric-discipline.md` | 4,819 B，结构完整，是 12-19「预填后台长任务数值」踩坑的展开 | ✅ 有效 |
| `scripts/verify_curator_pass.py` | **实跑 exit 0**（8 项检查全绿） | ✅ 有效 |
| `scripts/measure_skill_md_chars.py` | 重写版；**实跑** exit 1（headroom 156 < 1,000 ⇒ 正确报 THIN） | ✅ 有效 |
| `SKILL.md` | version 1.51.0 → **1.52.0** + `last_verified` 12-19 + 新增「快照数值纪律」节 | ✅ 有效 |

⇒ **全部有效 ⇒ 不重写 ⇒ `git add -A` 补做入库**（含未跟踪文件，
因为 `git add -u` 会漏掉它们 —— §陷阱 44 的结构性成因）。

---

## 六、⭐ 本轮 SKILL.md 增量瘦身（§陷阱 41 / 53 持续治理）

开局 **99,844 字符 / 余量仅 156**（远低于 1,000 安全线 ⇒ **先压后写**）。
最终 **98,728 字符 / 余量 1,272** ✅（**压了 1,116 字符 / 5 处**）。

**压点纪律**：只压「**详情已在 references/ 里**」的**复述 → 指针**，
**判据一字未减**；压前断言详情文件仍含关键锚点，压后做三项核验。

| # | 压点 | 省 |
|---|---|---|
| 1 | §陷阱 44 末段的「本轮 SKILL.md 瘦身三处压点」复述 → 指向 `skill-md-char-budget-governance.md` §三 | 97 |
| 2 | §陷阱 44 的 **12-13 harness bug 细节**（`git -c` 被当子命令等）→ 精简（完整版在 `references/guard-script-verification.md` §四之二/§四之三） | 261 |
| 3 | §陷阱 44 **重复的「三条 git 核验命令」块**（与 §一 那一处完全重复）→ 只保留指针 | （并入 2） |
| 4 | 共享文件「双向流动」段的 **11-24 会话数字**（sha1 / 2494 行 / 46 sections）→ 只保留判据 | 241 |
| 5 | `git push` 传输恢复的**三个变体逐条叙述**（12-07 / 12-13 / 12-17）→ 合并为「共同点 + 统一处置」（完整表在 `references/git-push-transport-recovery.md`） | 443 |

**⭐ 顺带修掉一处「同一文件内自相矛盾的过期数值」**（§「压点要顺手校验当前值」）：
SKILL.md 的「健康检查」小节写着 **inexbot-open floor = 944**，
而 `scripts/check_proxy_health.py` **自 2026-12-12 起已把 floor 抬到 945**
⇒ 按 SKILL.md 的旧值理解会以为「内存落后磁盘」是常态 ⇒ **已改正为 945**。
（`inexbot` 的 floor = 562 仍有效，未动。）

**压后三项核验全过**：`check_heading_dups.py` → `new: 1`（12-19 新增节，属合法新增）、
无重复标题；`verify_curator_pass.py` → 围栏配平（166 fences）/ 114 个标题 /
34 个 reference 全部存在（1 个姊妹路径假阳性）/ **exit 0**；
`check_duplicate_blocks.py` → 全 OK。

---

## 七、proxy 全程零 restart（本轮未做任何部署动作）

| 判据 | 结果 |
|---|---|
| 爬前 `/health` | 已是 **945 / 565**（内存 == 磁盘）⇒ **不需要 restart** |
| `check_proxy_staleness.py` | `live == HEAD`（`b9def11`）⇒ **行为等价** |
| `check_proxy_env.py --units` | 5 变量四处 sha12 逐项一致 ⇒ **无需部署** |
| `check_reload_timer.py` | 重载链存活（tid=2375209），内存/磁盘同步 |
| journal 切片 | 0×500 / 0×502 / 0×503 / 0×RELOAD FAILED |

⇒ **未执行任何 `systemctl restart`** ⇒ 与姊妹 KB 同窗口并发的 crawler + 探针
**互不打断**（日志名带 KB 名后缀，两库不覆盖）。

---

## 八、遗留

**无**（本轮所有产物已入库，见 §九）。

---

## 九、提交与推送

- commit **`0094525`**（8 files, 529 insertions, 77 deletions）：
  `docs: add 12-20 crawl snapshot; trap44 round 26; slim skill md by 1116 chars`
  （**纯 ASCII commit message**，避免 §陷阱 5 `confusable_text` 拦截）
- ⚠️ **HTTPS push 遇 `GnuTLS recv error (-110)`**（§陷阱 35）⇒ 按既定判据
  **不重试长超时**，直接切 **SSH 通道** ⇒ **一次成功**（`a0d9bb5..0094525`）
- ⇒ `git merge-base --is-ancestor 0094525 refs/remotes/sshcheck/main` = **IN remote: YES**
- ⚠️ 本地 `git log` 显示 `a0d9bb5`（姊妹 KB 的并发 commit）夹在 `ceff91d` 与本轮之间
  ⇒ **良性竞态**（§陷阱 4：两边改的是同一处、内容一致）
- **收尾四项核验全过**：7 个新增/修改物逐个 `git cat-file -e 0094525:<file>` = **OK**
  / `git status --short` **空** / `git ls-files --others --exclude-standard` **空**
  / 本地 HEAD == 远端 HEAD == `0094525`

---

## 十、判据索引（本轮新增/固化的可执行判据）

1. **§陷阱 44 第 26 次复现** —— `Last run = ok` 仍留未入库 ⇒ 第 0 步三连**无条件**执行。
2. **「压点要顺手校验当前值」** —— 本轮实测：floor 944 是过期值（实际 945）⇒
   压点时必须 grep 脚本里的实际常量，**不能只搬会话细节**。
3. **重复块压点法** —— 同一 SKILL.md 里**两处列出同一条命令** ⇒ 一处压成指针，
   一处留全 ⇒ 省 261 字符且**判据零损失**。
4. **「多个变体 → 共同点 + 统一处置」压法** —— 12-07/12-13/12-17 三个 push 变体
   逐条叙述 → 合并成「共同点（探针假绿）+ 统一处置（HTTP/1.1 → SSH）」⇒ 省 443 字符。
