# 12-22 爬取快照（inexbot-open）

> ⚠️ **本快照里凡是来自「后台长任务」的数字（e2e 探针的耗时/状态码/次数），
> 一律先写「⏳ 待回填」；等任务真正结束再回填** —— §快照数值纪律
> （`references/snapshot-numeric-discipline.md`）。
> **绝不允许**用「上一轮的数据」或「看起来合理的值」预填。

## 一、爬取结果

| 项目 | 值 |
|---|---|
| 站点 | https://open.inexbot.com |
| 发现页面 | **945**（990 个 hash） |
| 抓取结果 | **成功 945 / 945** |
| 耗时 | **0:05:07** |
| **网络抓取次数** | **0**（`grep -c "✓"` = 0 ⇒ 全缓存命中） |
| `raw/` 今日被写文件数 | **0**（`find -newermt` = 0） |
| `md/` 今日被重写文件数 | **0** |
| 结论 | ⇒ **上游零变更** |

## 二、索引状态

| 项目 | 值 |
|---|---|
| index.json | **945 entries / 3,129,508 bytes**（mtime 2026-12-22 11:06:20） |
| locale 分布 | zh=589 / en=178 / kr=178 |
| md/ 文件 | 2078 total（1900 locale-prefixed / 178 stale bare 死缓存） |
| `check_crawl_state.py` verdict | **IDENTICAL to previous crawl**（逐字节相同） |
| 稳态轮次 | **连续第 10 轮** 与 12-13 … 12-21 逐字节相同 |

> 📌 字节数 **3,129,508** 已连续 10 轮未变（12-13 起）。

## 三、标准验证序列（全部零网络 / 秒级）

| 步骤 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **FAIL（exit 1）** —— 上轮留 **14 处**未入库 ⇒ 见 §四 |
| 1 | `check_crawl_state.py` | exit 0 —— IDENTICAL / 945 / 3,129,508 B |
| 2 | `check_index_hygiene.py` | exit 0 —— 零宽 0 / 空标题 0 / 幻影 token 0 / 旧 API 0（空 snippet 34 = 上游空目录页） |
| 2b | `check_duplicate_blocks.py` | exit 0 —— SKILL.md + 全部 references 无重复块 |
| 2c | `check_mass_deletion.py` | exit 0 —— +60/−0 行，无可疑删除规模 |
| 2c | `check_skill_md_integrity.py` | exit 0 —— **四问全过** |
| 2e | `check_snapshot_index_coverage.py` | exit 0（**修缺口后**）—— **77/77 快照都有索引行** |
| — | `check_heading_dups.py --repo .` | exit 0 —— 64 heading，工作树无重复 |
| 3 | `check_retrieval_chain.py` | exit 0 —— **静默降级 0**，短正文 4（上游伺服报警占位页） |
| 4 | `check_proxy_health.py` | exit 0 —— inexbot-open **945** / inexbot **565**，loaded=True |
| 6 | `check_proxy_env.py --units` | exit 0 —— 5 变量 × (进程/代码/两份 unit) sha12 全部一致 |
| 7 | `check_proxy_staleness.py` | exit 0 —— 线上 == HEAD `b9def11`，**不需 restart** |
| 8 | `check_reload_timer.py` | exit 0 —— 重载链存活，内存/磁盘同步，下次重载 **15:25:39** |
| 6b | `check_url_to_index_key.py` | exit 0 —— **94/94 命中**，静默降级 0 |
| 6c | `check_citation_links.py` | exit 0 —— **60/60 全 200**，0×404 |
| — | `check_md_reachability.py` | exit 0 —— open 945/945、inexbot 565/565 全可达 |
| — | `check_token_consistency.py` | exit 0 —— 磁盘 945 / 内存 945，**token 级 0 处不一致** |
| 5 | `check_e2e_request.py` | ⏳ **待回填**（后台跑，见 §五） |

## 四、轮次第 0 步：上轮未入库工作的处置（§陷阱 44 第 28 次）

- `check_round_recovery.py` = **exit 1**，报出 **14 处**未入库
  （9 个 `M` 文档 + 5 个未跟踪 `??` 新增物）。
- 上轮 `Last run` = **`error: HTTP 429`**（Token Plan 用量上限）⇒ 按 §陷阱 14
  **它的报告结论一律作废**，但**磁盘产物通常有效** ⇒ **先核验事实，再决定要不要补做**。
- ⇒ 逐条读 diff 确认**全部有效** ⇒ **不重写** ⇒ `git add -A` 补做入库。
  - `SKILL.md`（瘦身 + 12-21 指针）—— 有效；
  - `references/batch-rewrite-safety.md`（移植规则 10/11）—— 有效；
  - `references/crawl-state-2026-12-20.md`（补 §九 提交结果）—— 有效；
  - `references/crawl-state-index.md`（12-21 索引行）—— 有效；
  - `references/shared-file-sync-integrity.md`（§二之五 引用完整性）—— 有效；
  - `references/shared-proxy-service-pitfalls.md`（**姊妹 agent 写入的陷阱 64**，+60 行）
    —— 三方比对确认**已收敛非孤儿产物**（姊妹工作树 == 姊妹 HEAD，两库 sha1 一致
    `7b4c57de17af0c`，3774 行）⇒ **照常采纳**；
  - `references/skill-md-char-budget-governance.md`（§九之六 压法 A/B）—— 有效；
  - `references/trap44-round-by-round.md`（§十五）—— 有效；
  - 5 个未跟踪新增物 —— `crawl-state-2026-12-21.md` /
    `crawl-state-2026-12-21-skill-updates.md` /
    `sister-write-port-and-compression-assertions.md` /
    `trap-64-abort-diagnosis.md` / `scripts/append_shared_trap.py` —— 全部有效。
- ⚠️ `references/shared-proxy-service-pitfalls.md` 的 +60 行**不是**我写的 ——
  是**姊妹 agent 在同窗口追加的陷阱 64** ⇒ 处置不能照搬「自己的 diff」那套。

## 五、端到端探针（e2e）

⏳ **待回填** —— 探针在轮次最开始后台起跑（§编排铁律），本快照撰写时尚未跑完。

- 查询数：12（3 个查询 × 4 次）
- 客户端 timeout：**1860s**（> proxy 上游 1800s ⇒ 不会拿到假 `000`）
- 结果：⏳ **待回填**
- 耗时区间：⏳ **待回填**
- 502 / 500 计数：⏳ **待回填**
- 日志：`/tmp/e2e-open-2026-12-22.log`

## 六、⭐ 本轮的两处「真实修复」（非例行）

### 6.1 12-21 的「⏳ 待回填」**据真实日志回填**（不是预填）

12-21 那轮的 e2e 探针**其实跑完了 12/12** —— 它的日志 `/tmp/e2e-open-2026-12-21.log`
于 **11:23** 写完（末行 `SUMMARY: 12/12 succeeded`），而该轮报告在 **11:20** 被 429 截断，
**只看到 9/12** ⇒ 于是快照里留下了三处「⏳ 待回填」。

⇒ 本轮**据日志回填**（§快照数值纪律「判据是能不能在日志里找到出处」）：
**12/12 全 200**、耗时 **13.4s – 375.9s**、**0×502 / 0×500**。

⭐ **元教训**：
> **「⏳ 待回填」不能靠「等下一轮顺手填」—— 下一轮若不查日志，就会永远留在文档里。**
> ⇒ **收尾前必须先 `grep -c "HTTP 200" <日志>` 对一遍日志**，
> **日志已存在就据实回填；日志不存在才留「待回填」并点名。**

### 6.2 快照覆盖率守卫抓到**真缺口**（§陷阱「文件在 ≠ 找得到」）

`check_snapshot_index_coverage.py` 报 **exit 1**：
`references/crawl-state-2026-12-21-skill-updates.md` **没有索引行**
⇒ 该文件在磁盘上、但 `references/crawl-state-index.md` 里**没有任何入口**
⇒ 「文件计数 / 行格式 / 被引用即存在」三问**全绿**，而那个快照**从此找不到**。

⇒ **已补**索引行 ⇒ 重跑 **exit 0（77/77）**。

⚠️ **注意 companion 文件也要登记** —— 上一轮新建了 `…-skill-updates.md`（快照的姊妹文件），
**只登记了主快照 `…-2026-12-21.md`** ⇒ 守卫按「**文件名全匹配**」判定
⇒ **companion 文件必须单独登记一行**（守卫不会自动补登记）。

## 七、SKILL.md 瘦身（§九之六 压法 A）

- 本轮开始余量 **185 字符**（< 1,000 安全线，**红线**）⇒ **先压后写**。
- 本轮需写入「12-22 最新一轮指针」⇒ 必须先腾出空间。
- 压 5 处（**均为「详情已在 references/ 里」的复述 → 指针**，判据零损失）：
  | # | 压点 | Δ |
  |---|---|---|
  | 1 | VitePress i18n 段的重复句（两处都指向同一份诊断文档） | −73 |
  | 2 | 共享文件同步节的「12-21 三条教训」复述 → 指针（详情在 `sister-write-port-and-compression-assertions.md` §一/§二/§三） | −100 |
  | 3 | §陷阱 44「11-21 现场」的 5 行 `git status` 清单 → 指针（`trap44-round-by-round.md` §二「11-21」） | −160 |
  | 4 | §一「核验命令」的 3 条 git 命令 → 指针（`check_round_recovery.py` 已含这三连） | −152 |
  | 5 | §陷阱 44 收尾清单里与 §一重复的 2 条 git 命令 → 指针 | −118 |
- ⇒ 合计 **−603 字符**：99,258 → **98,994**（余量 **1,006** ✅ 回到安全线之上）。
- ✅ **压缩后核验全过**：`check_heading_dups.py` exit 0（64 heading，new=0）/
  `check_duplicate_blocks.py` exit 0 / 代码围栏 **116 个**（偶数 ⇒ 配平）/
  `check_skill_md_integrity.py` **四问全过** / `check_mass_deletion.py` PASS。
- ⚠️ **压点前逐条断言了被压段落的锚点仍在 references/ 里**
  （`shared-file-sync-integrity.md` 的 §二之二/§二之三/§二之四、
  `sister-write-port-and-compression-assertions.md` 的 §一/§二/§三、
  `trap44-round-by-round.md` 的 §二「11-21」）⇒ **零信息损失**。

## 八、proxy 状态

- **未执行任何 `systemctl restart`** ⇒ 与姊妹 KB 同窗口并发的 crawler + 探针**互不打断**。
- 判据：`check_proxy_staleness.py` = 线上进程源码 == HEAD `b9def11`（**行为等价**）
  + `check_reload_timer.py` = 内存 945 == 磁盘 945（**已同步**）
  ⇒ **内容没变 + 代码没变 ⇒ 不 restart**（避免打断姊妹的探针）。
- 线上进程 PID **2164824**，启动于 2026-12-03 11:20:45；
  重载链定时器 tid=2398552，上次触发 **10:25:39**，**下次重载 15:25:39**。

## 九、遗留

- ✅ **无未入库工作**（本轮 `git add -A` 补做入库，见 §四）。
- ⏳ e2e 探针待回填（见 §五）。

---

## 十、判据索引（本轮新增/固化的可执行判据）

1. **§陷阱 44 第 28 次复现** —— 上轮 `Last run` = **`error: HTTP 429`** 仍留 **14 处**未入库
   ⇒ 第 0 步三连**无条件执行**；处置 = 逐条读 diff 确认有效 ⇒ **不重写** ⇒ `git add -A`。
2. **「⏳ 待回填」必须当场对日志核实** —— 日志已写完就**据实回填**，
   只有日志确实不存在才留占位 ⇒ **不能靠「下一轮顺手填」**（否则永久留下空洞）。
3. **companion 快照文件也要登记索引行** —— 守卫按**文件名全匹配**判定
   ⇒ `…-skill-updates.md` 这类带后缀的姊妹文件**必须单独登记一行**。
4. **压点要「换类别」而不是「加次数」** —— 本轮压的 5 处**全部**是
   「详情已在 references/ 里」的复述 ⇒ 收益大、零信息损失
   ⇒ 压前必须逐条断言锚点仍在。
