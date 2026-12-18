# 爬取快照 —— 2026-12-18（`inexbot-open`）

> 第 0.5 步量 SKILL.md 字符预算：**99,370 字符 / 余量 630** ⚠️（THIN，红线 1,000）
> ⇒ 本轮压点 **−484**（99,370 → 98,886 / 余量 **1,114** ✅）

---

## 一、结论（一句话）

**945 稳态**：`index.json` **3,129,508 bytes**，**与 12-13 / 12-14 / 12-15 / 12-16 / 12-17 逐字节相同**
（**连续第 6 轮**，sha256_12 `d8cd1a9a9e86`）⇒ **上游零变更**；
**网络抓取 = 0**、**md 重写 = 0**、**raw 重写 = 0**。
标准验证序列**全绿**；e2e **12/12 全 200**；全程**零 proxy restart**。
本轮重点：**补齐上一轮未入库的工作 + 修掉一处过期数值 + 按 §陷阱 41 做增量瘦身**。

---

## 二、爬取结果

| 项 | 值 |
|---|---|
| 发现页面 | **945**（990 个 hash） |
| 抓取成功 | **945 / 945** |
| 网络抓取（`✓` 行） | **0** ⇒ 全缓存命中 ⇒ 上游不可能变 |
| `raw/` 最新 mtime | **2026-12-11 11:01**（非今天）⇒ 佐证零抓取 |
| `md/` 今日重写文件数 | **0** |
| `raw/` 今日重写文件数 | **0** |
| `index.json` | **945 entries / 3,129,508 bytes**（mtime 2026-12-18 11:06:29） |
| locale 分布 | zh=589 / en=178 / kr=178 |
| 耗时 | **4:58**（0 抓取，常态区间） |
| `md/` 文件总数 | 2078（1900 locale 前缀 + 178 无前缀死缓存） |

### 上游零变更的三重判据（全部成立）

1. **docs 数持平 + 字节数完全相同**（3,129,508 == 12-17）⇒ 真稳态，逐字节一致；
2. **爬取日志 `✓` 行数 = 0** ⇒ 零网络请求；
3. **`raw/` 最新 mtime 停在 12-11**（非今天）⇒ 上游没有任何页面被重新抓取。

⇒ 判定为**真稳态**，无需 `diagnose_byte_change.py`（那是「字节数不同」时才用的）。

---

## 三、标准验证序列（全绿）

| # | 检查 | 结果 | exit |
|---|---|---|---|
| 0 | `check_round_recovery.py` | **检出 5 处未入库 + HEAD 未入远端**（见 §五） | 1（预期） |
| 0.5 | `measure_skill_md_chars.py` | 99,370 / 余量 630 ⚠️ ⇒ 压点后 98,886 / 余量 1,114 ✅ | 0 |
| 1 | `check_crawl_state.py` | **IDENTICAL**（945 / 3,129,508） | 0 |
| 2 | `check_index_hygiene.py` | 零宽 0 / 空标题 0 / 幻影 token 0 / 旧 API 可达 0 | 0 |
| 2b | `check_duplicate_blocks.py` + 回归 | 全部 OK；回归 **REGRESSION_OK 4/4** | 0 |
| 2c | `check_mass_deletion.py` + `check_skill_md_integrity.py` + 回归 | PASS；四问全过；回归 **REGRESSION_OK** | 0 |
| 3 | `check_retrieval_chain.py` | 静默降级 **0**；短正文 4（姊妹库 4 个一行伺服报警占位页） | 0 |
| 4 | `check_proxy_health.py` | inexbot-open **945** / inexbot **565**，均 loaded | 0 |
| 5 | `check_e2e_request.py` | **12/12 全 200**（见 §四） | 0 |
| 6 | `check_proxy_env.py --units` | 5 变量 × 3 处（线上 environ / `/etc` unit / repo unit）sha12 **逐项一致** | 0 |
| 6b | `check_url_to_index_key.py` | **94/94** 命中；无 800 字静默降级 | 0 |
| 6c | `check_citation_links.py` | **60/60 全 200**（cjk pool 587，0×404/0×网络错） | 0 |
| 6d | `check_url_forms.py --kb inexbot-open` | **DUAL**（两套并存）⇒ **不改代码**，保留 `url_suffix` 兼容层 | 0 |
| 6e | `check_snapshot_index_coverage.py` + 回归 | **71/71** 全覆盖；回归 **REGRESSION_OK 5/5** | 0 |
| — | `check_md_reachability.py` | **945/945**（本库）+ **565/565**（姊妹库）全部可达 | 0 |
| — | `check_token_consistency.py` | 两库 token 级不一致 **0** | 0 |
| — | `check_heading_dups.py --repo` | worktree 63 == HEAD 63，new **0** | 0 |
| 7 | `check_proxy_staleness.py` | **exit 0**（live == HEAD `b9def11`）⇒ **不需 restart** | 0 |
| 8 | `check_reload_timer.py` | **exit 0**（内存/磁盘 945==945 同步；下次重载 11:24:37） | 0 |
| — | journal 按进程切片 | **0×500 / 0×502 / 0×503**（3263 行，PID 2164824 自 12-03 11:20:45 起） | — |
| — | `diff_shared_pitfalls.py` | **IDENTICAL**（两库 sha1 `f0740c0e2dd1`，62 sections）⇒ 无需同步 | 0 |

---

## 四、e2e 端到端探针

**12/12 全 200**（`SUMMARY: 12/12 succeeded`），0×502 / 0×500 / 0×000。
耗时 **64.6 – 644.2s**（3 组查询各 4 次）：

| 查询 | 4 次耗时 | 结果 |
|---|---|---|
| C1102 控制器 通讯接口 有哪些 | 132.7 / 171.6 / **644.2** / 75.3 | 4×200 |
| 冲压工艺 手册 参数设置 | 68.1 / 66.2 / 80.7 / 64.6 | 4×200 |
| 示教器 操作手册 功能说明 | 107.6 / 113.1 / 93.4 / 97.3 | 4×200 |

- 最慢 **644.2s** 远低于 proxy 上游 timeout（**1800s**）⇒ **正常长尾**，非故障
  （同组另 3 次仅 75–172s ⇒ 差 3.8 倍，是**并发**所致：本轮姊妹 KB 的探针
  同时在压同一个 gateway —— 两库 cron 同窗口 11:00，属预期）。
- 客户端 timeout = **1860s**（> proxy 上游 1800s），符合 §22 ⇒ 无假 `000`。
- ⇒ **其余 11 步全绿也不能替代这一步**（随机 502 只有真正打完整请求才暴露）。

---

## 五、🔴 §陷阱 44 第 27 次复现 —— 上一轮未入库 + 未推送

第 0 步无条件跑 `check_round_recovery.py` 检出：

| 项 | 状态 |
|---|---|
| HEAD | `a6beefa`（12-17 那轮的 commit） |
| 远端 | `3e8c176`（**落后 1 个 commit**）⇒ **HEAD 未入远端** |
| 工作树 | **5 处脏**：3 个 ` M` + 2 个 `??` |

⇒ 12-17 那轮 `Last run` = **`error:`**（被 429 打断），报告正文里写的
「push 未完成 / 远端状态本轮未能确认」**与磁盘事实一致** ⇒
**处置：补 push（不重写内容）**。

### 本轮处置（逐条读 diff 判定有效后入库，**不重写内容**）

| # | 条目 | 判定 |
|---|---|---|
| 1 | `M SKILL.md` | 有效 —— 上轮写入 §二之四 指针 + §七 push-clamp 变体 |
| 2 | `M references/git-push-transport-recovery.md` | 有效 —— 新增 §七「push 撞 60s 前台工具上限」完整分析（68 行） |
| 3 | `M references/shared-file-sync-integrity.md` | 有效 —— 新增 §二之四「移植脚本自身带硬编码路径」（99 行） |
| 4 | `?? references/_measure_budget.py` | 有效 —— 一次性预算量脚本（**实跑 exit 0**，输出与 `scripts/measure_skill_md_chars.py` 一致） |
| 5 | `?? references/portability-and-push-clamp-lessons-2026-12-17.md` | 有效 —— 三条教训的摘要 + 最小复现（供回归造样本） |

⚠️ **「`ok` 不代表已入库，只有 `git status` 能定性」** —— 本轮 `Last run` 是 `error:`，
但**这不改变「磁盘产物通常有效」这一前提** ⇒ 逐条读 diff 后**补做入库**，不重写。

---

## 六、SKILL.md 字符预算（本轮压点）

| 项 | 值 |
|---|---|
| 开局 | **99,370 字符 / 余量 630** ⚠️（低于 1,000 红线） |
| 压点 1 | 三轮对照表（三行 markdown 表，14 行）⇒ 压成「0 / 7 / 6 处」+ 指针 ⇒ **−395** |
| 压点 2 | 「11-26 那轮尤其值得记」逐轮会话细节（5 行）⇒ 已在 `references/trap44-round-by-round.md` ⇒ **−258** |
| 压点 3 | **修正一处过期数值**：`-m 360` ⇒ 指向 11-05 修正后的 `-m 1860`（详见 §七）⇒ **+3** |
| 收尾 | **98,886 字符 / 余量 1,114** ✅ |

### 压前断言（§二之二 / §三）

- 压点 1 的详情（三轮对照表 + 判读顺序）在 **`references/cron-round-recovery-playbook.md` §二** ✓
  （`grep` 命中 `11-20 / 11-25 / 11-27` 三行 + 「只差跑一次测试」判据）；
- 压点 2 的详情（11-26 那 1 个未跟踪文件）在 **`references/trap44-round-by-round.md`** ✓
  （`grep` 命中 `### 11-26（1 处，值得记）` 与 `skill-manage-patch-verification.md`）。

### 压后三项核验

- `check_heading_dups.py --repo` ⇒ worktree **63** == HEAD **63**，new **0** ✅
- 代码围栏配平 ✅（`check_duplicate_blocks.py` 全 OK 覆盖 SKILL.md）
- 四问完整性 ⇒ `check_skill_md_integrity.py` **全部存在（含姊妹 KB 交叉引用）** ✅

---

## 七、⭐ 本轮修掉的一处**过期数值**（SKILL.md 内部自相矛盾）

**现象**：「验证「检索链路真的通」」小节里有一行：

> **客户端 `-m` 必须大于 proxy 的上游 timeout → 用 `-m 360`**（`-m 240` 现在偏小）。

但**同一小节下方 60 行处**的 11-05 修正明确写着：

> ③ **proxy `HERMES_TIMEOUT`** = **1800s** ✅ 已部署 ⇒ **客户端 `-m 1860`**。

⇒ **同一文件里两个不同数值并存** ⇒ 按上面那行操作会拿到**假 `000`（exit 28）**
（客户端先掐断 ⇒ 被误判成「检索崩了」）。

**处置**：把过期那行改为指向现值（`-m 1860`），**保留判据本身**
（「客户端 `-m` 必须大于 proxy 的上游 timeout」）—— 判据是长期有效的，数值是易漂的。
⚠️ 这正是 §「压点前必须核对所有『当前值』是否仍准确」的同类问题：
**压点不能只搬走会话细节，也必须顺手校验数值**。

---

## 八、其余状态

- **proxy 全程零 restart**：内存索引 == 磁盘索引（945==945）⇒ 内容无变化，无需为内容重启；
  `check_proxy_staleness.py` exit 0（live == HEAD `b9def11`）⇒ 代码也未陈旧。
- **姊妹 KB / proxy 仓库工作树均干净**（`## main...origin/main`，无脏文件）。
- **共享 pitfalls 文件两库 IDENTICAL** ⇒ 本轮无需同步（sha1 `f0740c0e2dd1`，62 sections）。
- **`raw/` 与 `md/` 均无今日重写** ⇒ 上游零变更的第三重证据。

---

## 九、本轮新增物（收尾必须逐个核验在 `git log` 里）

- `references/crawl-state-2026-12-18.md`（本文件）
- `references/crawl-state-index.md`（新增 12-18 索引行）
- `references/_measure_budget.py`（上轮遗留，本轮补入库）

⇒ 收尾核验：`git status --short` 空 + `git ls-files --others --exclude-standard` 空
+ `git merge-base --is-ancestor <commit> <tracking-ref>`。
