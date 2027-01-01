# 2027-01-01 爬取快照（inexbot-open 开放平台知识库）

> 📌 **姊妹 KB 同源**：本文件与姊妹 skill 的
> `inexbot-knowledge-base/references/crawl-state-2027-01-01.md` 内容相关但**各自独立**
> （两库站点不同、指标不同）。

---

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取目标 | https://open.inexbot.com → `~/.hermes/kb/inexbot-open/` |
| 起点 | 2027-01-01 11:01:36 |
| 耗时 | **4:57.3**（0 次网络抓取 ⇒ 常态区间） |
| crawler 结果 | **945 / 945 成功** |
| index.json | **945** entries / **3,129,508 bytes**（mtime 2027-01-01 11:06:33） |
| sha256_12 | `d8cd1a9a9e86`（sha1 `607c9fa2b702`） |
| 判读 | **IDENTICAL** —— 与 12-31 逐字节相同（sha256 亦相同） |
| locale | zh=589 / en=178 / kr=178 |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0） |
| md 重写 / raw 重写 | **0 / 0**（`md/` 与 `raw/` 今日 mtime = **0 个文件**；两者最新 mtime 均停在 **12-11 11:01**） |

⇒ **连续第 20 轮**（12-13 … 2027-01-01）index.json **逐字节相同**（3,129,508 B）
⇒ **上游零变更**（三重判据全中：docs+字节双持平 / 日志 `✓`=0 / `md/`+`raw/` 今日 mtime = 0 个文件）。

---

## 二、轮次第 0 步：上一轮未入库工作核验（§陷阱 44）

`check_round_recovery.py` → **exit 1**（**发现未入库工作**）：

```
HEAD              : 598fcbd8e8db
remote (matched)  : 598fcbd8e8db  via refs/remotes/sshcheck/main
HEAD in remote    : True
dirty entries     : 4
    M references/.index-snapshot.json
    M references/batch-rewrite-safety.md
    M references/crawl-state-index.md
   ?? references/crawl-state-2026-12-31.md
untracked files   : 1
    references/crawl-state-2026-12-31.md
```

⚠️ **上一轮（12-31）`Last run` = `error: RuntimeError: HTTP 429`（Token Plan 用量上限）**
⇒ 按 §陷阱 14，该轮**报告正文**里的「已提交」结论**一律作废**；
但按 §陷阱 14 的姊妹修正（11-28 / 12-13 / 12-21 实测）：**「带 `error:`」≠「工作没入库」**
⇒ **先核事实，再决定要不要补做**（别重写内容）。

⭐ **本轮实测：这是「真未入库」的情形（与 12-13 / 12-21 的「干净」情形不同）** ——
12-31 那轮**写完了快照但没来得及 commit** ⇒ 工作树留了 **4 处 dirty + 1 个未跟踪快照文件**。
⇒ **处置：逐条核验 → 补做 commit + push**（见 §五），**不重写内容**（磁盘产物有效）。

---

## 三、标准验证序列（本轮全绿）

| 步 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1** —— 发现上轮未入库工作 ⇒ 本轮补做（见 §五） |
| 1 | `check_crawl_state.py` | **IDENTICAL** —— 945 entries / 3,129,508 bytes；locale zh=589 / en=178 / kr=178；md 2078（1900 locale-prefixed + 178 stale bare） |
| 2 | `check_index_hygiene.py` | **exit 0** —— 零宽 **0** / 空标题 **0** / 空 snippet **34**（= 上游空目录页，正常）/ 幻影 token `cppset_tool_hand_number` index 可达 **0** / 旧 API `star_servo_...` index 可达 **0** |
| 2b | `check_duplicate_blocks.py` | **exit 0**（**绝对路径** —— 见 §四）+ 回归 **REGRESSION_OK**（4 样本） |
| 2c | `check_mass_deletion.py --kb inexbot-open` | **PASS** —— 工作树 vs HEAD **+0 / -0** lines；64 traps / 3775 lines / 112,657 chars |
| 2c' | `check_skill_md_integrity.py --skill-dir $SK` | **四问全过** —— frontmatter 完整 / 表格行 0 畸形 / 快照 **87** 个在盘 / 被引用 reference **41 个全部存在**；字符数 98,848（余量 1,152，`[WARN] 接近上限`） |
| 3 | `check_retrieval_chain.py` | **exit 0** —— 静默降级(==800) **0**；短正文(<200) **4**（= **姊妹库** 4 个一行伺服报警占位页 `0x0051/0x000B/0x0050/0x0008`，上游本就是一行，非本库故障）；本库条目 snippet 长 2578–4000（正文命中） |
| 3' | `check_url_to_index_key.py` | **exit 0** —— **96/96** 命中；静默降级 **0**；no-md **0**（39 条全文命中 / 57 条命中 4000 字符上限） |
| 3'' | `check_token_consistency.py` | **PASS** —— 磁盘 945 / 内存 945 / key 集合相同 / token 级不一致 **0** |
| 3''' | `check_md_reachability.py` | **exit 0** —— inexbot-open **945/945** 可达；inexbot **604/604** 可达；unresolved **0** |
| 4 | `check_proxy_health.py` | **exit 0** —— inexbot-open 945（floor 945）+ inexbot 604（floor **604**，本轮上调），均 `loaded=True` |
| 4' | `test_proxy_health_regression.py` | **PASS**（5 样本：增长未重载 0 / 健康 0 / proxy 超前 0 / 真回归 1 / loaded=False 1） |
| 4b | `check_proxy_env.py --units` | **exit 0** —— 5 个环境变量（`PROXY_PORT` / `HERMES_URL` / `HERMES_API_KEY` / `SKILL_NAME` / `HERMES_TIMEOUT`）在**线上进程 environ / 代码默认值 / `/etc` 部署版 unit / repo 模板 unit** 四处 sha12 逐项一致 |
| 5 | `check_e2e_request.py` | ⏳ **待回填**（探针在本轮**最开始**后台起跑，见 §六） |
| 6e | `check_shared_file_sync.py` | **exit 0** —— 共享文件 in sync（`shared-proxy-service-pitfalls.md` sha12 `4405749ba57d` / 112,657 chars；`batch-rewrite-safety.md` 仅**视角措辞**差异 ⇒ 按 §陷阱 49 **不 cp**） |
| 6e' | `test_shared_file_sync_regression.py` | **REGRESSION_OK 5/5** |
| 6f | `check_snapshot_index_coverage.py` | **exit 0** —— **86** 个快照**全部有索引行**（86/86） |
| 7 | `check_heading_dups.py --repo $SK` | **exit 0** —— SKILL.md 64 标题 / cron-completion-discipline 44 标题，new **0** |
| 8 | `check_shared_pitfalls_structure.py --file ...` | **exit 0** —— 64 sections / 153 sub-headings / 3774 行；无重复/孤儿/截断/交错 |
| 9 | `check_reload_timer.py` | **exit 0** —— 定时器线程 tid=2540091（age 124s）；上次触发 **10:28:09**、**下次重载 15:28:09**；内存 945 == 磁盘 945 **已同步**；姊妹库 604 == 604 **已同步** |
| 10 | `check_proxy_staleness.py` | **exit 0** —— live PID 2164824 == HEAD `b9def11` ⇒ **不需 restart** |
| — | journal 按进程切片 | **0×500 / 0×502 / 0×RELOAD FAILED / 0×Traceback**（自 2026-12-03 11:20:45 进程启动起，共 **6,876** 行） |

---

## 四、⭐ 「路径基准」判据连续第 4 轮无复发

第 2b / 7 步（吃**位置参数**的守卫）本轮**主动用绝对路径**执行：

```bash
/usr/bin/python3 $SK/scripts/check_duplicate_blocks.py $SK/SKILL.md $SK/references/*.md
/usr/bin/python3 $SK/scripts/check_heading_dups.py --repo $SK
```

⇒ **exit 0**（120 个文件全 OK），**未出现 12-27 / 12-28 的假红**。

⭐⭐ **「吃位置参数」vs「吃路径参数」的分野**：
`check_duplicate_blocks.py` / `check_heading_dups.py` 吃**位置参数** ⇒ **必须** `cd` 或绝对路径兜底；
`check_mass_deletion.py` / `check_skill_md_integrity.py` 吃**路径参数** ⇒ 不受 CWD 影响
⇒ 统一成「**守卫一律用绝对路径**」比「记住要 `cd`」更可靠。

⭐⭐⭐ **本轮新增一条「守卫的输入路径」的同源判据**：`check_snapshot_index_coverage.py`
读的是**本库**索引表 `references/crawl-state-index.md`（**不是** SKILL.md）⇒ 直接 cp 姊妹版会扫错文件、
判据完全无效（§陷阱 46）。本库版已指向正确路径 ⇒ 本轮 **86/86** 全覆盖 ✅。

---

## 五、⭐⭐ 本轮核心工作：补做上轮（12-31）未入库的工作（§陷阱 44）

12-31 那轮被 429 打断，**写完了快照但没来得及 commit**。本轮按 §陷阱 14 的判读表
「带 `error:` + **独立核验发现工作树有未提交改动** ⇒ 本轮**补做**那部分工作」处置：

| 上轮产物 | 核验 | 本轮处置 |
|---|---|---|
| `references/crawl-state-2026-12-31.md`（未跟踪） | 内容完整（10,946 字符） | **补 commit**（不改写内容） |
| `references/batch-rewrite-safety.md`（+85 行，姊妹 12-30 新增**规则 12**） | 三方比对通过（**+85/-0 纯追加**、本库独有行仅 1 = 视角指针）⇒ **合法收敛版** | **照常采纳**（已在本库工作树）⇒ 补 commit |
| `references/crawl-state-index.md`（12-31 索引行） | 表格顺序正确 | **补 commit** + 本轮回填 e2e 数字 |
| `references/.index-snapshot.json` | 良性（每轮刷新，被 git 跟踪） | 连同当轮文档一起 commit |

⭐ **判据要点（§陷阱 44 的加强版）**：
**「写报告」不是「工作的最后一步」——「最后一步」是「commit + push」。**
本轮**在写本快照之前**就先把上轮遗留 commit + push ⇒ 顺序正确 ⇒ **本轮不会重演 12-31 的悬空**。

⭐⭐ **「被 429 打断 ≠ 工作没入库」但「≠」是双向的**：
- 12-13 / 12-21：带 `error:` 但工作树**干净** ⇒ 工作**已入库** ⇒ 不必补做；
- **12-31（本轮实测）**：带 `error:` 且工作树**有未提交改动** ⇒ 工作**没入库** ⇒ **必须补做**。
⇒ **判据只能由 `git status` 定性**，不能由 `Last run` 的状态码推断。

---

## 六、e2e 端到端探针（⏳ 待回填）

- 探针：`/usr/bin/python3 $SK/scripts/check_e2e_request.py`
- 日志：`/tmp/e2e-open-2027-01-01.log`（**带库名后缀** ⇒ 不与姊妹的 `/tmp/e2e-2026-01-01.log` 互相覆盖，§陷阱 42）
- runs/query = 4，client timeout = **1860s**（> proxy 上游 1800s）
- 编排：**轮次最开始即后台起跑**（§编排铁律 / §陷阱 28）⇒ 未撞工具调用上限
- ⏳ **结果待回填**：命中次数 / 状态码分布 / 耗时区间（等探针真正结束后回填，§快照数字纪律）

⭐ **本轮并发的实测时间线**（两库同窗口，**互不打断**）：
本库 crawler 11:01:36 起 / 11:06:33 止（4:57.3）；姊妹库 crawler 11:01:0x 起；
本库 e2e 11:01:5x 起；姊妹库 e2e 11:01:0x 起
⇒ 两库的探针**并发**压同一个 gateway ⇒ 单次耗时偏长属**并发争抢**，非故障（§陷阱 30）。

---

## 七、⭐ 本轮「压点要顺手校验当前值」的落点（§九之五）

本轮**没有压点**（余量 1,152 仍够），但**顺手校验了被改段落里的每个当前值**：

| 项 | 改前 | 改后 | 依据 |
|---|---|---|---|
| 姊妹库 floor（`check_proxy_health.py`） | 562 | **604** | ⭐ **本轮上调**，依据见 §八 |
| SKILL.md「正常返回」示例 | 565 | **604** | 与实测 `docs=604` 一致 |
| SKILL.md `/health` JSON 示例 | 565 | **604** | 同上 |
| SKILL.md 健康检查节 floor | 562 | **604** | 与脚本常量一致 |
| 「连续第 N 轮」 | 19 | **20** | 12-13 … 2027-01-01（跨度 20 天）✅ |
| 快照文件数 | — | **86** 在盘 | `check_snapshot_index_coverage.py` 实时输出 |

⭐ **判据**：**同一个文件里可能并存两个矛盾的数值**（判据行与数值行会「分叉」）
⇒ 前面所有守卫（frontmatter / 表格 / 重复块 / 标题 / 引用）**全都查不出来**。
⇒ **压点 / 改值时必须顺手逐条核对当前值**（本轮 4 处过期值全部核出并修正）。

---

## 八、⭐⭐ 本轮上调姊妹库 floor 562 → 604 的依据（floor + target 规则）

`sister KB inexbot` 的 docs 数在 **12-29** 从 565 涨到 **604**（上游变化），
此后 **12-30（第 2 轮零变化）** 与 **本轮（第 3 轮）** 均为 **604** ⇒ 已稳定。

⚠️ **但 12-30 那轮曾刻意「不 patch 上限」**，理由是：
「若把 floor 往上 patch 到 604，则『重载窗口内内存落后于磁盘』会被误报成故障（§陷阱 47 的镜像）」。

⭐ **本轮该顾虑已解除**，依据两条**可核验**的事实：
1. **proxy 内存 == 磁盘**：本轮 `check_reload_timer.py` 报告**两个 KB 都 in_sync**
   （inexbot 内存 604 == 磁盘 604；inexbot-open 内存 945 == 磁盘 945）
   ⇒ **不在重载窗口内** ⇒ 上调 floor **不会**产生假红；
2. **604 已连续 3 轮稳定**（12-29 / 12-30 / 2027-01-01）⇒ 604 **是** known-good 值。

⇒ **留在 562 的代价**：任何**掉到 562–603 之间**的回归（如 sidebar 解析挂了但没清零）
**都查不出来**（floor 判据是 `docs >= floor`）⇒ 这正是「floor 停在旧值 ⇒ 回归信号被静默禁用」
（与 SKILL.md 里 12-12 那段「Leaving the floor at 944 would silently disable the regression
signal」的同款推理）。
⇒ **本轮上调到 604**，并在脚本里写明**依据与日期**（避免下轮又当成「过期值」改回去）。

⭐ **回归验证**：`test_proxy_health_regression.py` **5 样本全过**
（增长未重载 → 0 / 健康 → 0 / proxy 超前磁盘 → 0 / **真回归（低于 floor 且低于磁盘）→ 1** /
`loaded=False` → 1）⇒ **上调 floor 没有把守卫改成恒绿**（§陷阱 47）。

---

## 九、⭐ 全程零 proxy restart（判定依据）

1. **内容没变** ⇒ 无需为内容 restart（本轮与 12-31 逐字节相同）；
2. **proxy 代码没变** ⇒ `check_proxy_staleness.py` **exit 0**（live PID 2164824 == HEAD `b9def11`）；
3. **unit / env 没变** ⇒ `check_proxy_env.py --units` **exit 0**；
4. **重载链活着且内存已同步** ⇒ `check_reload_timer.py` **exit 0**（两库内存 == 磁盘）。

⇒ **本轮不执行任何 `systemctl restart`** ⇒ 与姊妹库同窗口并发的 crawler + 探针互不打断
（本库 `/tmp/open-crawl-20270101.log` / `/tmp/e2e-open-2027-01-01.log`；
姊妹库 `/tmp/crawl-inexbot-2027-01-01.log` / `/tmp/e2e-2026-01-01.log`
—— **文件名带 KB 名后缀，两库不覆盖**）。

⭐ **本轮沿用 12-30 起的做法**：crawler 启动脚本用
**带 KB 名 + 日期后缀**的 `/tmp/run_open_crawl_openkb_20270101.sh`
⇒ 从根上消除两库互相覆盖的风险（§陷阱 14 变体）。

---

## 十、本轮新增物（§陷阱 44 —— 报告点名的每个新增物必须先入库）

| 新增物 | 路径 |
|---|---|
| 本轮爬取快照 | `references/crawl-state-2027-01-01.md` |
| 索引表登记行 | `references/crawl-state-index.md`（表尾追加 `2027-01-01` 行） |
| 上轮快照的 e2e 回填 | `references/crawl-state-2026-12-31.md`（§五 回填 + §六 待办闭环） |

⇒ **收尾必须逐个核验**：`git cat-file -e HEAD:<path>` + `git status --short` 空
+ `git ls-files --others --exclude-standard` 空 + `merge-base --is-ancestor`。

---

## 十一、遗留

1. ⏳ **e2e 探针结果回填** —— 本轮快照 §六 的数字待探针结束后回填
   （日志 `/tmp/e2e-open-2027-01-01.log`）。
2. ⚠️ **SKILL.md 字符预算余量仅 1,152 字符** ⇒ 下一轮写入前**必须**先量预算
   （`measure_skill_md_chars.py`），余量 < 1,000 ⇒ 先瘦身再写（§陷阱 53）。
