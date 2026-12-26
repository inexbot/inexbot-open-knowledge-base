# 2026-12-25 爬取快照（inexbot-open 开放平台知识库）

> 📌 **姊妹 KB 同源**：本文件与姊妹 skill 的
> `inexbot-knowledge-base/references/crawl-state-2026-12-25.md` 内容相关但**各自独立**
> （两库站点不同、指标不同）。

---

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取目标 | https://open.inexbot.com → `~/.hermes/kb/inexbot-open/` |
| 起点 | 2026-12-25 11:02:28 |
| 耗时 | **5:07.6**（0 次网络抓取 ⇒ 常态区间） |
| crawler 结果 | **945 / 945 成功** |
| index.json | **945** entries / **3,129,508 bytes**（mtime 2026-12-25 11:07:36） |
| 判读 | **IDENTICAL** —— 与 12-24 逐字节相同 |
| locale | zh=589 / en=178 / kr=178 |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0） |
| md 重写 / raw 重写 | **0 / 0**（`raw/` 最新 mtime 停在 **12-11 11:01**，非今天） |

⇒ **连续第 13 轮**（12-13 … 12-25）index.json **逐字节相同**（3,129,508 B，sha256_12 `d8cd1a9a9e86`）
⇒ **上游零变更**（三重判据全中：docs+字节双持平 / 日志 `✓`=0 / `raw/` 今日 mtime = 0 个文件）。

---

## 二、轮次第 0 步：上一轮未入库工作核验（§陷阱 44 第 30 次复现）

`check_round_recovery.py` → **exit 1**，发现 **3 处**上一轮（12-24）遗留未入库：

```
M  SKILL.md
?? references/guard-normalization-and-false-red.md
?? references/shared-file-sync-probe.md
```

⇒ **逐条读 diff 判定内容全部有效**（12-24 那轮的 version 1.55.0→1.56.0 + last_verified 12-23→12-24、
第 6f 步「共享文件同步探针」条目、`§陷阱 44` 判据行补锚点、以及两份 12-24 新写的 reference 文档）
⇒ **不重写** ⇒ 按 §陷阱 44「`git add -A`（`git add -u` 会漏未跟踪文件）」**补做入库**。

⭐ **判据要点**：`git ls-files --others --exclude-standard` 必须为空
—— 这一步专门抓「报告点名的 `??` 新增物漏 add」。

---

## 三、字符预算治理（第 13 次）

开局：**99,636 字符 / 余量 364** ⇒ **低于 1,000 安全线**（§陷阱 53 ⇒ `skill_manage patch` 会被拒
⇒ 整轮产出无法落盘）⇒ **先瘦身再写**。

压法（压法 ④「详情已在 references/ 里、SKILL.md 只是复述」⇒ 零信息损失）：

| 压点 | 内容 | 处置 |
|---|---|---|
| §陷阱 44 详述段 | 11-21 现场叙事（与上文 §一 重复叙述） | 压成一句 + 指向 `cron-completion-discipline.md` |
| 第 5 步「勿删」段 | 「其余 4 步全绿不能替代 e2e」的依据 | 保留（`e2e-request-probe.md` 有依据但本条是**可执行判据**） |
| Local security policy 清单 | 6 类拦截写法的完整清单 | **压成 4 类 + 指针** ⇒ 完整表见 `shared-proxy-service-pitfalls.md` §陷阱 7（两库通用，**是超集**） |
| 「双方各有独有 section」段 | 11-06 的行数/字节数瞬时值 | 压成一句（数字是那一轮的瞬时值，不该在 SKILL.md 常驻） |
| §陷阱 44 复现计数 | 「已连续十二轮复现（2026-11-26 → 12-06）」 | 改「已连续多轮复现（2026-11-26 起）」⇒ **避免每轮吃预算** |
| restart 时机 | 「本轮 11:02:57 restart 未打断对方」 | 改「姊妹 KB 的探针通常 11:07 起跑（比本库晚）」⇒ **去掉实例值** |

⇒ **压前逐条断言锚点仍在**（`cron-completion-discipline.md` / `trap44-round-by-round.md` /
`e2e-request-probe.md` / `shared-proxy-service-pitfalls.md` / `shared-pitfalls-applicability.md` /
`guard-script-verification.md` / `skill-md-char-budget-governance.md` /
`cron-round-recovery-playbook.md` / `crawl-state-2026-11-20.md` **全部 grep 到**）⇒ **零信息损失**。

**压点后**：**98,609 字符 / 余量 1,391** ✅（**净压 −1,027**）
⇒ 压点后核验全过：重复块守卫 exit 0 / 标题重复 exit 0（`new: 0`）/ 四问全过 / mass-deletion PASS。

⭐ **元教训（本轮再次印证）**：压点**不只是**搬走会话细节 ——
必须**顺手校验被压段落里的「当前值」**（§九之五）：本轮就把「已连续十二轮复现」的**计数**改成了
不随轮次增长的表述，避免它每轮吃预算（与 §陷阱 41 同源）。

---

## 四、标准验证序列（全绿）

| 步骤 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1**（发现上轮 3 处未入库 ⇒ 本轮补做） |
| 1 | `check_crawl_state.py` | **IDENTICAL**（945 / 3,129,508 B / 逐字节持平） |
| 2 | `check_index_hygiene.py` | **exit 0** —— 零宽 **0** / 空标题 **0** / 幻影 token **0** / 旧 API 可达 **0** / 空 snippet **34**（上游空目录页，正常） |
| 3 | `check_retrieval_chain.py` | **exit 0** —— 静默降级（==800）**0**；短正文（<200）**4** = **姊妹库**的 4 个一行伺服报警占位页（`0x0051`/`0x000B`/`0x0050`/`0x0008`，61–71 B ⇒ **上游本来就短**） |
| 4 | `check_proxy_health.py` | **exit 0** —— inexbot-open 945（floor 945）+ inexbot 565（floor 562），均 `loaded=True` |
| 4b | `check_token_consistency.py` | **PASS** —— 磁盘 945 == 内存 945，token 级不一致 **0** |
| 4c | `check_md_reachability.py` | **exit 0** —— inexbot-open **945/945** + inexbot **565/565** 可达 |
| 6 | `check_proxy_env.py --units` | **exit 0** —— 线上进程 5 个环境变量 + `/etc` 部署版 unit + repo 模板 unit，sha12 逐项一致（含 `HERMES_TIMEOUT=1800`） |
| 7 | `check_proxy_staleness.py` | **exit 0** —— live PID 2164824（Dec 3 起）== HEAD `b9def11` ⇒ **不需要 restart** |
| 8 | `check_reload_timer.py` | **exit 0** —— 重载链存活，下次重载 **13:26:23**；内存 945 == 磁盘 945 **已同步** |
| 2b | `check_duplicate_blocks.py` | **exit 0**（SKILL.md + 全部 references/*.md） |
| 2b' | `test_check_duplicate_blocks.py` | 4 样本回归 OK |
| 2c | `check_mass_deletion.py` + `check_skill_md_integrity.py` | **PASS**（+0/−0）+ 四问全过 |
| 2c' | `test_check_mass_deletion.py` / `test_skill_md_integrity.py` | 回归 OK |
| — | `check_heading_dups.py --repo .` | **exit 0**（worktree new: **0**） |
| 6b | `check_url_to_index_key.py` | 命中 **93/93**（本库 key = 明文中文 ⇒ 整体 `unquote()`；姊妹库 = 已编码 ⇒ 只换 `%26`/`%2B`） |
| 6c | `check_citation_links.py` | **60/60 全 200**（cjk pool 587），0×404，0 网络错误 |
| 6d | `check_url_forms.py --kb inexbot-open` | **DUAL**（两套并存）⇒ **不改代码**，保留 `url_suffix` 兼容层；5 条 `.html` 404 **全是目录页** ⇒ 本库走裸路径路由 ⇒ 非故障 |
| 6e | `check_snapshot_index_coverage.py` | **79/79**（每份 `crawl-state-*.md` 都有索引行） |
| 6f | `check_shared_file_sync.py` | **exit 0** —— `batch-rewrite-safety.md` 仅差**视角措辞**（按 §陷阱 49 **不 cp**）+ `shared-proxy-service-pitfalls.md` **sha12 一致** |
| 6f' | `test_shared_file_sync_regression.py` | **`REGRESSION_OK 5/5`** |
| — | `check_shared_pitfalls_structure.py --file ...` | **exit 0** —— 64 sections / 153 sub-headings / 3774 行，结构完好 |
| — | `test_shared_pitfalls_structure.py` | 完好文件 exit 0 / 损坏样本 exit 1（能报出 DUPLICATE_BLOCK） |
| — | `check_duplicate_blocks.py`（共享 pitfalls 侧） | exit 0 |
| — | `check_skill_md_integrity.py --skill-dir .` | 四问全过（字符数 98,609） |

---

## 五、e2e 端到端探针

✅ **12/12 全 200**（**12.8–277.8s**，**0×502 / 0×500 / 0×000**）

判据：**>800 正文命中 / ==800 静默降级 / 502 = gateway 侧超时**；客户端 `-m 1860`（> proxy 上游 1800s）。

> 📌 **12-26 轮回填**（据真实日志 `/tmp/e2e-open-2026-12-25.log`，**非预填** —— §快照数值纪律
> 「判据是能不能在日志里找到出处」）：
> 3 条查询 × 4 次 = 12 次全 200，末行 `SUMMARY: 12/12 succeeded`；
> 最慢 **277.8s**（「示教器 操作手册 功能说明」第 1 次）远低于 proxy 上游 1800s ⇒ **正常长尾，非故障**。
> ⭐ 元教训（与 12-22 那轮同源）：**「⏳ 待回填」必须当场对日志核实** ——
> 12-25 报告正文被 429 截断时只看到探针未跑完，但磁盘上的日志**已经跑完**；
> ⇒ 「被 429 打断」≠「磁盘产物不完整」⇒ **先核事实，再决定要不要补做**（§陷阱 14 / §七）。

---

## 六、零 proxy restart

本轮**全程零 restart** ⇒ 判据链：

1. 爬**前** `check_proxy_health.py` 已是 945（= 磁盘值）⇒ 内容没变 ⇒ **不需要为内容 restart**；
2. `check_proxy_staleness.py` **exit 0**（live == HEAD `b9def11`，AST 指纹一致）⇒ **不需要为代码 restart**；
3. `check_reload_timer.py` **exit 0** 且内存 945 == 磁盘 945 **已同步** ⇒ 5h 自动重载链活着。

⇒ 与姊妹 KB 同窗口并发（其 crawler 11:01 起、其探针 11:05 起）**互不打断**
（日志文件名带 KB 名后缀：本次 `/tmp/e2e-open-2026-12-25.log` vs 姊妹 `/tmp/e2e-2026-12-25.log`）。

journal 按进程切片（PID 2164824，2026-12-25 全天）：**0×500 / 0×502 / 0×503**（22 行）。

---

## 七、收尾

- `git add -A` ⇒ commit ⇒ push ⇒ 核验远端（`merge-base --is-ancestor`）。
- ⛔ **收尾纪律（§陷阱 44）**：**「写报告」不是最后一步，「commit + push」才是。**
  报告点名的**每个新增物**都要逐个核验已在 `git log` 里。
- ⚠️ **姊妹 KB 的 repo 不替它提交**（它自己的 cron 的职责）——
  本轮观察到姊妹库工作树有 `?? scripts/check_encoding_corruption.py` +
  `?? scripts/test_check_encoding_corruption.py`（未跟踪）⇒ **只在报告里点名**。

---

## 八、产物位置

- 本轮快照：`references/crawl-state-2026-12-25.md`
- 索引表：`references/crawl-state-index.md`（本文件新增一行）
- 压点纪律：`references/skill-md-char-budget-governance.md` §三 / §九之五
- 收尾纪律：`references/cron-completion-discipline.md`、`references/trap44-round-by-round.md`
- 共享文件同步探针：`references/guard-normalization-and-false-red.md`、`references/shared-file-sync-probe.md`
