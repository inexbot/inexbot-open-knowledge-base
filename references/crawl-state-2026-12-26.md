# 2026-12-26 爬取快照（inexbot-open 开放平台知识库）

> 📌 **姊妹 KB 同源**：本文件与姊妹 skill 的
> `inexbot-knowledge-base/references/crawl-state-2026-12-26.md` 内容相关但**各自独立**
> （两库站点不同、指标不同）。

---

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取目标 | https://open.inexbot.com → `~/.hermes/kb/inexbot-open/` |
| 起点 | 2026-12-26 11:00:29 |
| 耗时 | **5:11.3**（0 次网络抓取 ⇒ 常态区间） |
| crawler 结果 | **945 / 945 成功** |
| index.json | **945** entries / **3,129,508 bytes**（mtime 2026-12-26 11:05:41） |
| 判读 | **IDENTICAL** —— 与 12-25 逐字节相同 |
| locale | zh=589 / en=178 / kr=178 |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0） |
| md 重写 / raw 重写 | **0 / 0**（`raw/` 最新 mtime 停在 **12-11 11:01**，非今天） |

⇒ **连续第 14 轮**（12-13 … 12-26）index.json **逐字节相同**
（3,129,508 B，sha256_12 `d8cd1a9a9e86`）
⇒ **上游零变更**（三重判据全中：docs+字节双持平 / 日志 `✓`=0 / `raw/` 今日 mtime = 0 个文件）。

---

## 二、轮次第 0 步：上一轮未入库工作核验（§陷阱 44 第 31 次复现）

`check_round_recovery.py` → **exit 1**，发现 **5 处**上一轮（12-25）遗留未入库：

```
 M  SKILL.md
 M  references/.index-snapshot.json
 ?? references/crawl-state-2026-12-25.md
 ?? references/guard-normalization-and-false-red.md
 ?? references/shared-file-sync-probe.md
```

⚠️ **上一轮 `Last run` = `error: RuntimeError: HTTP 429`（Token Plan 用量上限）**
⇒ 按 §陷阱 14，该轮**报告正文**里的「已提交」结论**一律作废**；
但 §陷阱 14 的姊妹修正（11-28 / 12-13 实测）明确：**「带 `error:`」≠「工作没入库」**
⇒ **先核事实，再决定要不要补做**（别重写内容）。

⇒ **逐条读 diff 判定内容全部有效**：

| 未入库项 | 判定 |
|---|---|
| `SKILL.md`（+46/−55） | version 1.55.0→**1.56.0**、last_verified 12-23→**12-24**、第 6f 步「共享文件同步探针」条目、`§陷阱 44` 判据行补锚点、Local security policy 清单压成 4 类 + 指针 ⇒ **全部有效** |
| `references/crawl-state-2026-12-25.md`（149 行） | 12-25 那轮的完整快照（§一–§八齐全）⇒ **有效**（仅 e2e 段落待回填，见 §五） |
| `references/guard-normalization-and-false-red.md`（263 行） | 12-24 写的「恒红」侧方法论（姊妹 KB 同源）⇒ **有效** |
| `references/shared-file-sync-probe.md`（169 行） | 12-24 写的共享文件同步探针说明（姊妹 KB 同源）⇒ **有效** |
| `references/.index-snapshot.json` | **良性**（每轮刷新，被 git 跟踪） |

⇒ **不重写** ⇒ 按 §陷阱 44「`git add -A`（`git add -u` 会漏未跟踪文件）」**补做入库**。

⭐ **判据要点**：`git ls-files --others --exclude-standard` 必须为空
—— 这一步专门抓「报告点名的 `??` 新增物漏 add」。

---

## 三、字符预算治理（第 14 次）

开局：**98,609 字符 / 余量 1,391** ⇒ **高于 1,000 安全线** ⇒ 无需先瘦身。

⇒ 本轮 SKILL.md **净变更 = 0 字符**（只做「最新一轮」指针更新）
⇒ 12-25 那轮已压到 **98,609 / 余量 1,391** ✅，本轮沿用该值。

---

## 四、标准验证序列（全绿）

| 步骤 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1**（发现上轮 5 处未入库 ⇒ 本轮补做） |
| 1 | `check_crawl_state.py` | **IDENTICAL**（945 / 3,129,508 B / 逐字节持平） |
| 2 | `check_index_hygiene.py` | **exit 0** —— 零宽 **0** / 空标题 **0** / 幻影 token **0** / 旧 API 可达 **0** / 空 snippet **34**（上游空目录页，正常） |
| 3 | `check_retrieval_chain.py` | **exit 0** —— 静默降级（==800）**0**；短正文（<200）**4** = **姊妹库**的 4 个一行伺服报警占位页（`0x0051`/`0x000B`/`0x0050`/`0x0008`，61–71 B ⇒ **上游本来就短**） |
| 4 | `check_proxy_health.py` | **exit 0** —— inexbot-open 945（floor 945）+ inexbot 565（floor 562），均 `loaded=True` |
| 4b | `check_token_consistency.py` | **PASS** —— 磁盘 945 == 内存 945，token 级不一致 **0** |
| 4c | `check_md_reachability.py` | **exit 0** —— inexbot-open **945/945** + inexbot **565/565** 可达 |
| 6 | `check_proxy_env.py --units` | **exit 0** —— 线上进程 5 个环境变量 + `/etc` 部署版 unit + repo 模板 unit，sha12 逐项一致（含 `HERMES_TIMEOUT=1800`） |
| 7 | `check_proxy_staleness.py` | **exit 0** —— live PID 2164824（Dec 3 起）== HEAD `b9def11` ⇒ **不需要 restart** |
| 8 | `check_reload_timer.py` | **exit 0** —— 重载链存活，下次重载 **14:26:37**；内存 945 == 磁盘 945 **已同步** |
| 2b | `check_duplicate_blocks.py` | **exit 0**（SKILL.md + 全部 references/*.md） |
| 2c | `check_mass_deletion.py` + `check_skill_md_integrity.py` | **PASS**（+0/−0）+ 四问全过（字符数 98,609） |
| — | `check_heading_dups.py --repo .` | **exit 0**（worktree new: **0**） |
| 6b | `check_url_to_index_key.py` | 全部命中，**静默降级（==800）0**、**no-md lookup 0** |
| 6c | `check_citation_links.py` | **60/60 全 200**（cjk pool 587），0×404，0 网络错误 |
| 6d | `check_url_forms.py --kb inexbot-open` | **DUAL**（两套并存）⇒ **不改代码**，保留 `url_suffix` 兼容层；`.html` 404 全是**目录页** ⇒ 本库走裸路径路由 ⇒ 非故障 |
| 6e | `check_snapshot_index_coverage.py` | **exit 1 → 修复 → exit 0（80/80）**（见 §五） |
| 6f | `check_shared_file_sync.py` | **exit 0** —— `batch-rewrite-safety.md` 仅差**视角措辞**（按 §陷阱 49 **不 cp**）+ `shared-proxy-service-pitfalls.md` **sha12 一致**（112,657 chars） |
| — | `check_shared_pitfalls_structure.py --file ...` | **exit 0** —— 64 sections / 153 sub-headings / 3774 行，结构完好 |

---

## 五、⭐⭐ 快照覆盖率守卫抓到「12-25 快照无索引行」的真缺口

`check_snapshot_index_coverage.py` → **exit 1**：

```
[FAIL] 1 snapshot(s) have NO index row:
  - references/crawl-state-2026-12-25.md
```

⇒ 该文件在磁盘上，但 `references/crawl-state-index.md` 里**没有任何入口**
⇒ 「文件计数 / 行格式 / 被引用即存在」三问**全绿**，而那个快照**从此找不到**
（**这就是「5th question」** —— 守卫说明里专门点名的那一条）。

⚠️ **根因**：12-25 那轮被 **429 打断** ⇒ 快照文件写完了，但**索引表没来得及补行**
⇒ **「被 429 打断」≠「磁盘产物不完整」** —— 产物在，只是**索引入口**漏了。

⇒ **已补**索引行 ⇒ 重跑 **exit 0（80/80）** ✅。

⭐ **元教训**：**429 打断会留下「半成品索引」** —— 主文件在、索引入口缺
⇒ 下轮第 0 步必须跑覆盖率守卫（**不能只看 `git status`**，那只会说「有未跟踪文件」，
不会说「有文件没有入口」）。

⭐⭐ **另：12-25 的 e2e 段落本轮据真实日志回填**
（`/tmp/e2e-open-2026-12-25.log` → 末行 `SUMMARY: 12/12 succeeded`，
**12.8–277.8s / 0×502 / 0×500 / 0×000**）⇒ **非预填**（§快照数值纪律
「判据是能不能在日志里找到出处」）
⇒ 与 12-22 那轮同源教训：**「⏳ 待回填」必须当场对日志核实**。

---

## 六、e2e 端到端探针

**⏳ 待回填**（探针仍在后台运行 —— §快照数值纪律：**绝不用上一轮数据预填**）。

判据：**>800 正文命中 / ==800 静默降级 / 502 = gateway 侧超时**；客户端 `-m 1860`（> proxy 上游 1800s）。

---

## 七、零 proxy restart

本轮**全程零 restart** ⇒ 判据链：

1. 爬**前** `check_proxy_health.py` 已是 945（= 磁盘值）⇒ 内容没变 ⇒ **不需要为内容 restart**；
2. `check_proxy_staleness.py` **exit 0**（live == HEAD `b9def11`，AST 指纹一致）⇒ **不需要为代码 restart**；
3. `check_reload_timer.py` **exit 0** 且内存 945 == 磁盘 945 **已同步** ⇒ 5h 自动重载链活着。

⇒ 与姊妹 KB 同窗口并发（其 crawler 11:01 起、其探针 11:05 起）**互不打断**
（日志文件名带 KB 名后缀：本次 `/tmp/e2e-open-2026-12-26.log` vs 姊妹 `/tmp/e2e-2026-12-26.log`）。

---

## 八、收尾

- `git add -A` ⇒ commit ⇒ push ⇒ 核验远端（`merge-base --is-ancestor`）。
- ⛔ **收尾纪律（§陷阱 44）**：**「写报告」不是最后一步，「commit + push」才是。**
  报告点名的**每个新增物**都要逐个核验已在 `git log` 里。
- ⚠️ **姊妹 KB 的 repo 不替它提交**（它自己的 cron 的职责）—— 只在报告里点名。

---

## 九、产物位置

- 本轮快照：`references/crawl-state-2026-12-26.md`
- 索引表：`references/crawl-state-index.md`（本文件新增一行）
- 压点纪律：`references/skill-md-char-budget-governance.md` §三 / §九之五
- 收尾纪律：`references/cron-completion-discipline.md`、`references/trap44-round-by-round.md`
- 快照数值纪律：`references/snapshot-numeric-discipline.md`
