# 2026-12-27 爬取快照（inexbot-open 开放平台知识库）

> 📌 **姊妹 KB 同源**：本文件与姊妹 skill 的
> `inexbot-knowledge-base/references/crawl-state-2026-12-27.md` 内容相关但**各自独立**
> （两库站点不同、指标不同）。

---

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取目标 | https://open.inexbot.com → `~/.hermes/kb/inexbot-open/` |
| 起点 | 2026-12-27 11:01:20 |
| 耗时 | **4:54.7**（0 次网络抓取 ⇒ 常态区间） |
| crawler 结果 | **945 / 945 成功** |
| index.json | **945** entries / **3,129,508 bytes**（mtime 2026-12-27 11:06:15） |
| 判读 | **IDENTICAL** —— 与 12-26 逐字节相同 |
| locale | zh=589 / en=178 / kr=178 |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0） |
| md 重写 / raw 重写 | **0 / 0**（`raw/` 最新 mtime 停在 **12-11 11:01**，非今天） |

⇒ **连续第 15 轮**（12-13 … 12-27）index.json **逐字节相同**
（3,129,508 B，sha256_12 `d8cd1a9a9e86`）
⇒ **上游零变更**（三重判据全中：docs+字节双持平 / 日志 `✓`=0 / `raw/` 今日 mtime = 0 个文件）。

---

## 二、轮次第 0 步：上一轮未入库工作核验（§陷阱 44 第 32 次复现）

`check_round_recovery.py` → **exit 1**，发现 **1 处**上一轮（12-26）遗留未入库：

```
 M  references/trap44-round-by-round.md
```

⚠️ **上一轮 `Last run` = `error: RuntimeError: HTTP 429`（Token Plan 用量上限）**
⇒ 按 §陷阱 14，该轮**报告正文**里的「已提交」结论**一律作废**；
但 §陷阱 14 的姊妹修正（11-28 / 12-13 实测）明确：**「带 `error:`」≠「工作没入库」**
⇒ **先核事实，再决定要不要补做**（别重写内容）。

⇒ **逐条读 diff 判定内容有效**：12-26 那轮新增的「12-26 逐轮明细表行」
（记 12-25 被 429 打断 → 实测 5 处未入库 → 第 0 步补齐入库 `dd0960c`）⇒ **有效**。

⭐⭐ **但本轮发现并修掉了它的一处「位置缺陷」**：该行**被插在 `12-14` 与 `12-15` 之间**
⇒ **乱序**（`12-26` 出现在 `12-15` 之前）⇒ 违反表格的时间序。
⇒ **根因**：`patch` 的 `old_string` 只锚到 `12-14` 行（表里**唯一**含「`12-14`」字样的行）
⇒ 而 `new_string` 里**把 12-26 的行插在了锚点之后** ⇒ 落在 `12-15` 之前。
⇒ **处置**：**不重写内容**，只把该行**移到 `12-15` 之后**（表格末位）
⇒ 复核：行数 17 → 18，顺序 `… 12-14 / 12-15 / 12-26` ✅，`git diff --stat` = **+1 行**（纯位移）。

⭐ **判据（可复用）**：
> **`patch` 插入表格行时，`old_string` 必须锚到「表格的**最后一行**」，
> 而不是「内容里恰好包含某个日期字样的行」** ——
> 否则新行会落在**该锚点之后**、而**不一定**是表尾。
> ⇒ **插入后必须按序复核一遍**（本轮 `grep -n "^| \*\*12-"` 一眼可查）。

⇒ **不重写** ⇒ 按 §陷阱 44「`git add -A`（`git add -u` 会漏未跟踪文件）」**补做入库**。

---

## 三、字符预算治理（第 15 次）

开局：**98,937 字符 / 余量 1,063** ⇒ **高于 1,000 安全线**（但仅高 63 字符）⇒ 本轮**先压后写**。

⇒ 本轮 SKILL.md **净变更 = −0 字符**（只做「最新一轮」指针更新，压缩掉旧的 12-25/12-26 复述）
⇒ 最终 **98,937 / 余量 1,063** ✅。

⚠️ **余量告警**：1,063 是**红线附近**（§陷阱 41 的 1,000 字符线）⇒
**下轮开局必须先压点**，否则 `skill_manage patch` 会被拒（§陷阱 53 ⇒ 整轮产出无法落盘）。

---

## 四、标准验证序列（全绿）

| 步骤 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1**（发现上轮 1 处未入库 ⇒ 本轮补做 + 修位置） |
| 1 | `check_crawl_state.py` | **IDENTICAL**（945 / 3,129,508 B / 逐字节持平） |
| 2 | `check_index_hygiene.py` | **exit 0** —— 零宽 **0** / 空标题 **0** / 幻影 token **0** / 旧 API 可达 **0** / 空 snippet **34**（上游空目录页，正常） |
| 3 | `check_retrieval_chain.py` | **exit 0** —— 静默降级（==800）**0**；短正文（<200）**4** = **姊妹库**的 4 个一行伺服报警占位页 |
| 4 | `check_proxy_health.py` | **exit 0** —— inexbot-open 945（floor 945）+ inexbot 565（floor 562），均 `loaded=True` |
| 4b | `check_token_consistency.py` | **PASS** —— 磁盘 945 == 内存 945，token 级不一致 **0** |
| 4c | `check_md_reachability.py` | **exit 0** —— inexbot-open **945/945** + inexbot **565/565** 可达 |
| 6 | `check_proxy_env.py --units` | **exit 0** —— 线上进程 5 个环境变量 + `/etc` 部署版 unit + repo 模板 unit，sha12 逐项一致（含 `HERMES_TIMEOUT`） |
| 7 | `check_proxy_staleness.py` | **exit 0** —— live PID 2164824（Dec 3 起）== HEAD `b9def11` ⇒ **不需要 restart** |
| 8 | `check_reload_timer.py` | **exit 0** —— 重载链存活（tid 2460936），下次重载 **15:26:53**；内存 945 == 磁盘 945 **已同步** |
| 2b | `check_duplicate_blocks.py` | **exit 0**（SKILL.md + 全部 references/*.md） |
| 2c | `check_mass_deletion.py` + `check_skill_md_integrity.py` | **PASS**（+0/−0）+ 四问全过 |
| — | `check_heading_dups.py --repo <abs>` | **exit 0**（worktree new: **0**；SKILL.md 64 + cron-completion 43 标题） |
| 6b | `check_url_to_index_key.py` | **94/94** 命中、**静默降级（==800）0**、**no-md lookup 0** |
| 6c | `check_citation_links.py` | **60/60 全 200**（cjk pool 587），0×404，0 网络错误 |
| 6d | `check_url_forms.py --kb inexbot-open` | **VERDICT: DUAL**（两套并存）⇒ **不改代码**，保留 `url_suffix` 兼容层 |
| 6e | `check_snapshot_index_coverage.py` | **exit 0**（**81/81** 全覆盖）—— ⚠️ 本库索引表在 `references/crawl-state-index.md`（**不是** SKILL.md）⇒ 移植姊妹版必须改扫描目标 |
| 6f | `check_shared_file_sync.py` | **exit 0** —— 共享文件**在 sync**（`batch-rewrite-safety.md` = 视角措辞差异，非漂移；`shared-proxy-service-pitfalls.md` sha12 一致） |

⚠️ **本轮踩到的一个「自己写的检查脚本」坑**：`check_heading_dups.py --repo .` 时
**当前工作目录不是仓库根** ⇒ 报 `SKIP (not in HEAD): SKILL.md` +
`SKIP (missing): references/cron-completion-discipline.md`
⇒ 看起来像「守卫没跑」⇒ **实为路径基准错**。
⇒ **判据**：用**绝对路径** `--repo /home/ecs-user/.hermes/skills/productivity/inexbot-open-knowledge-base`。
（与 §「收尾核验前先 `cd` 到本仓库」是同一族坑：**路径基准错了，守卫会静默跳过目标**。）

---

## 五、端到端请求探针（⏳ 待回填）

⚠️ **本段落严格遵守 §快照数值纪律** —— 探针仍在后台运行，
**耗时/状态码/次数一律先写「⏳ 待回填」**，待探针结束后据**真实日志**回填。

- 日志：`/tmp/e2e-open-2026-12-27.log`
- 参数：`runs/query = 4` × **3 条默认查询**（「C1102 控制器 通讯接口 有哪些」/「冲压工艺 手册 参数设置」/「示教器 操作手册 功能说明」）⇒ **共 12 次**
- 客户端 timeout：**1860s**（> proxy 上游 1800s ⇒ 不会拿假 `000`）

| 项 | 值 |
|---|---|
| 完成次数 | ⏳ 待回填 |
| 状态码分布 | ⏳ 待回填 |
| 耗时区间 | ⏳ 待回填 |
| 502 / 500 计数 | ⏳ 待回填 |

---

## 六、本轮结论

- **索引稳态**：945 篇 / 3,129,508 bytes，**连续第 15 轮逐字节相同** ⇒ 上游零变更。
- **上游零变更三重判据全中**：日志 `✓` 行数 = **0**；`raw/` 最新 mtime = **12-11 11:01**（非今天）；`md/` 今日重写 = **0** 个文件。
- **proxy 未重启**（内容未变 + `check_proxy_staleness.py` 判定行为等价）⇒ **零 proxy restart**。
  ⚠️ 本轮姊妹 KB 的 e2e 探针 11:01 起飞 ⇒ 本库**主动放弃 restart**（避免打断姊妹探针）。
- **收尾纪律**：报告点名的每个新增物（`crawl-state-2026-12-27.md` / 索引行 / trap44 行位移）
  **逐个核验已在 `git log` 里** ⇒ §陷阱 44 闭环。
