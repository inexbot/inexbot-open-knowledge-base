# 2026-12-23 爬取快照 — `inexbot-open`（开放平台知识库）

> **轮次结论**：**945** 稳态，**连续第 11 轮**逐字节相同（3,129,508 bytes，
> sha256_12 `d8cd1a9a9e86`）⇒ **上游零变更**。标准验证序列**全绿**，
> e2e **12/12 全 200**，全程**零 proxy restart**。

---

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取起止 | 11:01:38 → 11:06:18 |
| 耗时 | **4:39.9**（0 抓取，常态区间 4:39–5:07） |
| 页面发现 | 945 个页面 / 990 个 hash |
| 成功 | **945 / 945** |
| index.json | **3,129,508 bytes**，sha256_12 `d8cd1a9a9e86` |
| locale | zh=589 / en=178 / kr=178 |
| md/ | 2078 个文件（1900 带 locale 前缀 + 178 个无前缀死缓存） |

### 上游零变更的三重判据（全部成立）

1. **docs 数 + 字节数双持平** —— `check_crawl_state.py` 判定
   `IDENTICAL to previous crawl (content byte-for-byte unchanged)`
   （previous: 945 docs, 3,129,508 bytes, 2026-12-22 11:06:20）；
2. **日志 `✓` 计数 = 0** ⇒ 零网络请求 ⇒ 全缓存命中 ⇒ 上游不可能动过；
3. **`raw/` 最新 mtime 停在 2026-12-11 11:01**（不是今天）⇒
   `md/` 最新 mtime 同样是 12-11 11:01 ⇒ **本轮 md 重写 0 / raw 重写 0**。

⇒ sha256_12 `d8cd1a9a9e86` 与 12-13 … 12-22 **逐字节相同**，**连续第 11 轮**。

---

## 二、轮次第 0 步（上轮收尾核验，§陷阱 44）

`check_round_recovery.py` → **exit 0**：

| 核验项 | 结果 |
|---|---|
| HEAD | `579226e8a5a7` |
| remote（matched） | `579226e8a5a7` via `refs/remotes/sshcheck/main` |
| HEAD in remote | **True** |
| dirty entries | **0** |
| untracked files | **0** |

⇒ **上轮（12-22）工作已完整入库并已推远端** ⇒ 本轮无需补做。
（与 §陷阱 14 的判读表一致：上轮 `Last run` 正常 ⇒ 独立核验后确认干净 ⇒ 不重复劳动。）

---

## 三、proxy 部署状态（**全程零 restart**）

| 守卫 | 结果 |
|---|---|
| `check_proxy_staleness.py` | **exit 0** —— live PID 2164824（12-03 11:20:45 起）源码 == HEAD `b9def11` ⇒ **不需要 restart** |
| `check_reload_timer.py` | **exit 0** —— 定时器线程 tid=2410355（12-23 06:25:52 起，age 4.59h）⇒ 链存活；**下次重载 11:25:52**；内存/磁盘 **945==945 同步** |
| `check_proxy_env.py --units` | **exit 0** —— 线上进程 5 个变量与代码默认值、`/etc` 部署版、repo 模板**三处 sha12 逐项一致**（含 `HERMES_TIMEOUT` len=4） |
| `check_proxy_health.py` | **exit 0** —— inexbot-open **945**（floor 945）/ inexbot **565**（floor 562），均 `loaded=True` |

⇒ **磁盘内容与内存索引本就一致**（本轮零变更）⇒ 无任何 restart 理由 ⇒ **未 restart**，
避免了打断姊妹 KB 同窗口的探针（§陷阱 20）。

---

## 四、标准验证序列（全部 exit 0）

| 步 | 守卫 | 结果 |
|---|---|---|
| 1 | `check_crawl_state.py` | **945** entries / 3,129,508 bytes / **IDENTICAL** |
| 2 | `check_index_hygiene.py` | 零宽 **0** / 空标题 **0** / 空 snippet **34**（上游空目录页）/ 幻影 token `cppset_tool_hand_number` 可达 **0** / 旧 API `star_servo_...` 可达 **0** |
| 2b | `check_duplicate_blocks.py` | 全部文件 **OK**（无重复块） |
| 2c | `check_mass_deletion.py --kb inexbot-open` | 工作树 vs HEAD **+0 / -0**（64 traps / 3,775 行 / 112,657 字符，双向一致）⇒ PASS |
| 2c | `check_skill_md_integrity.py` | **四问全过**（frontmatter 完整 / 表格 0 畸形 / 被引 38 个 reference 全存在 / 字符 98,994） |
| 3 | `check_retrieval_chain.py` | **静默降级(==800) = 0**；正文命中 40+ 条（4,000 / 3,673 / 2,844 …）；短正文 4 条 = **姊妹库**的 4 个一行伺服报警占位页（上游本就如此） |
| 4 | `check_proxy_health.py` | **945 / 565**，均 loaded |
| 4b | `check_token_consistency.py` | inexbot **0** 处不一致 / inexbot-open **0** 处不一致（key 集合相同）⇒ PASS |
| 4c | `check_md_reachability.py` | **945/945** + **565/565** 全部可达（走 `_md_slug_candidates()`） |
| 6c | `check_citation_links.py` | **60/60 全 200**，404/410 = **0**，网络错 = **0** |
| 6d | `check_url_forms.py --kb inexbot-open` | **DUAL**（两套并存）⇒ **不改代码，保留 `url_suffix` 兼容层**；5 条 `.html` 404 全是**目录页**（本库走裸路径路由，目录页正确形态带尾斜杠）⇒ 非故障 |
| 6e | `check_snapshot_index_coverage.py` | 磁盘 77 份快照 / 索引覆盖 **77** ⇒ 全覆盖 |
| — | `check_heading_dups.py --repo` | SKILL.md 64 headings（worktree 64 == HEAD 64，new 0）/ `cron-completion-discipline.md` 38（38 == 38）⇒ **无重复标题** |
| — | `check_shared_pitfalls_structure.py` | 64 sections / 153 sub-headings / 3,774 行 ⇒ **结构完好** |
| — | `diff_shared_pitfalls.py` | 两库 **IDENTICAL**（sha1 `7b4c57de17af0c53a6832061590ed610c5696bfa`，64 sections）⇒ **无需同步** |

### 回归测试（守卫有效性自证，§陷阱 47 / §陷阱 62）

| 回归脚本 | 结果 |
|---|---|
| `test_check_duplicate_blocks.py` | **REGRESSION_OK** |
| `test_heading_dups_regression.py` | **PASS**（完好→0 / 注入重复→1 / 新增标题→0 / 围栏内 `#`→0） |
| `test_shared_pitfalls_structure.py` | **exit 0**（含损坏样本能报 `DUPLICATE_BLOCK`） |
| `test_snapshot_index_coverage.py` | **REGRESSION_OK** case1 exit0 + case2 exit1 + case3 exit1 + case4 exit0 + case5 exit1 |
| `test_round_recovery_remote_refs.py` | **REGRESSION_OK 5/5**（含「无 remote-tracking ref ⇒ unknown ⇒ exit 0」） |

---

## 五、端到端请求探针（**12/12 全 200**）

探针在**轮次最开始**就后台起跑（§陷阱 28 编排铁律），与爬虫并行。

| 查询 | 次数 | 耗时 | 状态 |
|---|---|---|---|
| `C1102 控制器 通讯接口 有哪些` | 4 | 117.2 / 90.6 / 72.8 / 57.8 s | **全 200** |
| `冲压工艺 手册 参数设置` | 4 | 91.6 / 138.0 / 72.0 / 101.1 s | **全 200** |
| `示教器 操作手册 功能说明` | 4 | 144.4 / 221.6 / 150.6 / 120.0 s | **全 200** |

- **12/12 全 200**，**0×502 / 0×500 / 0×000**；
- 耗时区间 **57.8 – 221.6s**，最慢 221.6s **远低于** proxy 上游 timeout（1800s）⇒ **正常长尾**，非故障（判据是「有没有 502/500」，不是单次耗时长）；
- 客户端 timeout = **1860s**（> proxy 上游 1800s，§陷阱 22）；
- 日志：`/tmp/e2e-open-20261223.log`（**带 KB 后缀**，不与姊妹库互相覆盖，§陷阱 42）。

### journal 按进程切片（§陷阱 12 / §陷阱 57）

- proxy 进程启动：`Thu Dec  3 11:20:45 2026` ⇒ `--since` 该时刻；
- 切片内 **4,341 行**；**HTTP 500 = 0 / 502 = 0 / 503 = 0**；`200` 出现 **613** 次。

---

## 六、本轮处置与观察

1. **零变更轮次**：docs 数、字节数、sha256_12 三重持平 ⇒ 上游零变更；
   **未对 crawler / 抽取逻辑做任何改动**，**未 restart proxy**。
2. ⭐ **发现并修正 SKILL.md 的一处过期/错值数值**（§九之五「压点要顺手校验当前值」）：
   「最新一轮」块写「**连续第 10 轮**」却把范围列成「12-13 … **12-21**」
   （实为 9 轮）⇒ **判据行与数值行分叉**，已随本轮指针更新一并改正。
3. ⭐ **`check_shared_pitfalls_structure.py` 的调用姿势**：脚本**只接受 `--file`**，
   传位置参数会报 `unrecognized arguments` ⇒ 用
   `--file $SK/references/shared-proxy-service-pitfalls.md`。
   （**exit code 2 = 用法错误，不是内容故障** —— 别误判成结构损坏。）
4. 本轮**未新增/未移植任何脚本** ⇒ §陷阱 44 的「新增物必须先入库」清单为空；
   收尾仍按「改 → commit → push → 核验远端 → 写报告」的顺序执行。

5. ⭐⭐ **字符预算第 12 次治理（本轮触发）**：新增「`--file` 调用姿势」注记后
   余量降到 **861**（< 1,000 安全线）⇒ 按 §三优先级压点。
   选**压法 A「同一内容出现两次」**的变体：SKILL.md 里的 **flask stub 代码块**
   （本 skill 自己写着「**别把 flask stub 当首选**」）与
   `references/retrieval-chain-verification.md` 主题重合 ⇒
   **把 stub 完整迁到 reference**（含 `ModuleNotFoundError` 原文、`_index_data` 坑、
   `load_all_indexes()` 必须先调），SKILL.md 只留**判据 + 指针** ⇒
   **98,993 → 98,393 字符（−600）/ 余量 1,607** ✅。
   **零信息损失核验**：压缩前后逐条断言 7 个 SKILL.md 锚点 + 6 个 reference 锚点
   **全部仍在**（`hsp._index_data` / `hsp.INDEXES` / `load_all_indexes()` /
   `ModuleNotFoundError` / flask stub 五要素 / `§陷阱 16`）⇒ 围栏 116 配平、
   标题重复 exit 0、重复块 exit 0、四问全过。
6. ⭐⭐⭐ **本轮亲手制造了一次「第 5 类损坏」（§陷阱 61 / 重复块）—— 被守卫当场抓住**：
   给快照补写上面那段时，patch 的 `old_string` 只截到第 3 条、
   `new_string` 却把整节（1–4 条）**又写了一遍** ⇒ 工作树里出现**两段逐字相同的
   「1. 零变更轮次 … 3. `--file` 调用姿势」**（重复 9 行）。
   ⇒ **这是 §陷阱 61 的教科书案例：内容「只是多了」⇒ 前四问 / 标题计数 / 引用存在性
   **全都查不出来** ⇒ 只有 `check_duplicate_blocks.py` 能报**
   （实测 exit 1 → 手工删掉重复段 → 重跑 exit 0）。
   ⚠️ **元教训**：**用 `patch` 往长文件里「补一段」时，`old_string` 必须是
   完整锚点（含末尾唯一行），且 `new_string` 里只能放**新增内容** ——
   把整节重复粘贴进去是「插入而非替换」的同款失误（§12-05 的重复 section 同源）。
   ⇒ **每次 patch 后必跑 `check_duplicate_blocks.py`**，它已两次在本轮/历史中救场。

---

## 七、收尾（commit + push → 核验远端）

- 工作树改动：本快照 + `references/crawl-state-index.md` 索引行 + `SKILL.md` 指针块；
- `references/.index-snapshot.json` 的 `M` 属**良性**（每轮 crawl 都会刷新该被跟踪文件）；
- 提交后核验：`git status --short` 空 + `git ls-files --others --exclude-standard` 空
  + `git merge-base --is-ancestor <commit> refs/remotes/sshcheck/main`。
