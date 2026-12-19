# 爬取快照 — 2026-12-19

## 一、爬取结果

| 项 | 值 |
|---|---|
| 源站 | https://open.inexbot.com |
| 爬取耗时 | **5:01**（0 抓取，常态区间） |
| 成功 / 总数 | **945 / 945** |
| index.json | **3,129,508 bytes** |
| 上一轮字节数 | **3,129,508 bytes**（12-18） |
| **verdict** | **IDENTICAL**（内容逐字节未变） |
| locale 分布 | zh=589 / en=178 / kr=178 |
| md/ 文件 | 2078 总数（1900 带 locale 前缀 + 178 陈旧裸名） |

**连续第 7 轮逐字节相同**（12-13 / 12-14 / 12-15 / 12-16 / 12-17 / 12-18 / 12-19，
sha256_12 = `d8cd1a9a9e86`）⇒ 上游自 12-11 那篇 zh-only 新增后**再无任何变动**。

### 上游零变更的三重判据（全部成立）

1. **docs 数 + 字节数双持平**：945 / 3,129,508 bytes，与 12-18 完全一致。
2. **网络抓取 = 0**：爬取日志 `grep -c "✓"` = **0** ⇒ 全缓存命中。
3. **`raw/` 最新 mtime 停在 2026-12-11 11:01**（非今天）⇒ 本轮**没有写入任何新 raw**。

⇒ **上游 open.inexbot.com 零变更**（真稳态，不是「docs 数持平但正文被改」）。

## 二、标准验证序列（全绿）

| 步 | 检查 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1** → 上轮留 5 处未入库（见 §四） |
| 1 | `check_crawl_state.py` | **IDENTICAL** ✅ |
| 2 | `check_index_hygiene.py` | **exit 0** ✅（零宽 0 / 空标题 0 / 幻影 token 0 / 旧 API 可达 0） |
| 2b | `check_duplicate_blocks.py` | **exit 0** ✅（SKILL.md + 全部 references） |
| 2c | `check_mass_deletion.py` + `check_skill_md_integrity.py` | **exit 0 / exit 0** ✅（四问全过） |
| 2d | `check_heading_dups.py` | **exit 0** ✅（worktree 63 / HEAD 63，无重复） |
| 3 | `check_retrieval_chain.py` | **exit 0** ✅（静默降级 0；4 条短正文=上游占位页） |
| 4 | `check_proxy_health.py` | **exit 0** ✅（inexbot-open 945 / inexbot 565，均 loaded=True） |
| 5 | `check_e2e_request.py`（后台） | **12/12 全 200** ✅（耗时 46.8–123.4s，无 502/500/000） |
| 6c | `check_citation_links.py` | **60/60 全 200** ✅ |
| 6d | `check_url_forms.py --kb inexbot-open` | **DUAL** ⇒ 不改代码，保留 `url_suffix` 兼容层 |
| 6b | `check_url_to_index_key.py` | **94/94** 命中，0 静默降级 ✅ |
| 6e | `check_snapshot_index_coverage.py` | **exit 0** ✅（72/72 快照有索引行） |
| — | `check_token_consistency.py` | **exit 0** ✅（inexbot-open 0 处不一致） |
| — | `check_reload_timer.py` | **exit 0** ✅（重载链存活；下次重载 12:24:52；内存==磁盘） |
| — | `check_md_reachability.py` | **exit 0** ✅（inexbot-open 945/945、inexbot 565/565 可达） |
| — | `check_shared_pitfalls_structure.py` | **exit 0** ✅（两库 62 sections 结构完好） |
| — | `diff_shared_pitfalls.py` | **IDENTICAL** ⇒ 共享文件无需同步 |

**全程零 proxy restart**（内容未变 + 代码未变 ⇒ 无 restart 理由；
重载链存活且内存已等于磁盘 ⇒ 重启只会引入无谓竞态）。

## 三、e2e 探针耗时明细（12/12 全 200，探针已结束）

| 查询 | 4 次耗时 |
|---|---|
| C1102 控制器 通讯接口 有哪些 | 46.8 / 53.5 / 77.4 / 68.9s |
| 冲压工艺 手册 参数设置 | 92.2 / 57.2 / 81.9 / 66.5s |
| 示教器 操作手册 功能说明 | 80.9 / 123.4 / 119.8 / 117.4s |

**12/12 succeeded，全部 200**，无 502 / 500 / `000`。

⭐ **长尾判读**：最长一次 123.4s，最短 46.8s（差 2.6 倍），
但 **123.4s ≪ 1800s**（proxy 上游 timeout）⇒ **未触发 502** ⇒ 判为**正常长尾**，
不是故障。判据是「有没有 502 / 500」，不是「单次耗时长」。
（姊妹 KB 探针同窗口在飞 ⇒ 长尾成因见 `references/e2e-request-probe.md` 的
「同组内方差 + 并发探针存在」归因法。）

⚠️ **本轮自己踩了一次该坑的镜像（已修正）**：初稿曾按上一轮数据**预填**了尚未跑完的耗时
⇒ 写快照时探针只跑到 6/12 ⇒ **数值一律等后台长任务真正结束再写**
（`references/crawl-state-index.md` §三「探针跑完后发现实际是别的查询 ⇒ 不得不追加一个
commit 修正」同源）⇒ 本轮**先写「待回填」，跑完再回填 + 追加 commit**，未污染历史。

## 四、🔴 §陷阱 44 第 25 次复现 —— 上轮（12-18）留 5 处未入库

第 0 步 `check_round_recovery.py` 报 **exit 1**：

```
 M SKILL.md
 M references/batch-rewrite-safety.md
 M references/cron-round-recovery-playbook.md
 M references/e2e-request-probe.md
 M references/skill-md-char-budget-governance.md
```

**上轮 `Last run` = `ok`（根本没被打断）** —— 再次印证「**没被打断 ≠ 已入库**」。

**处置（逐条读 diff 确认内容全部有效 ⇒ 不重写 ⇒ `git add -A` 补做入库）**：

| 文件 | 内容 | 处置 |
|---|---|---|
| `SKILL.md` | 补「收尾核验前先 `cd` 到本仓库」判据 + §九之五 指针 | ✅ 有效，已入库 |
| `references/batch-rewrite-safety.md` | 新增「规则 9：多行块的提取 —— 断言粒度要与被保护对象同粒度」+ §9b 锚点提取法 | ✅ 有效，已入库 |
| `references/cron-round-recovery-playbook.md` | §四 补「先 `cd` 到目标仓库」防误报段 | ✅ 有效，已入库 |
| `references/e2e-request-probe.md` | 修正过期数值 `-m 360`/「现 300s」→「1860」/「现 1800s」+ 长尾归因段 | ✅ 有效，已入库 |
| `references/skill-md-char-budget-governance.md` | 新增 §九之五「压点时顺手校验当前值」 | ✅ 有效，已入库 |

⇒ commit `f076c72`（**纯 ASCII commit message**，避免 §陷阱 5 的 `confusable_text` 拦截）。
⚠️ **本轮再次确认**：这些是**文档**（不 import proxy、不需跑），「已入库」即可；
**脚本**类新增物必须**当场跑过一次**才算已验证（§陷阱 46）。

## 五、⭐ 本轮 SKILL.md 瘦身（§陷阱 41 持续治理）

第 0.5 步量得：**99,274 字符，余量仅 726**（< 1,000 安全线）
⇒ **先瘦身再做任何写入**，否则 `skill_manage patch` 直接被拒（§陷阱 53）。

**本轮压掉 3 块（合计 −331 字符），最终 98,943 字符 / 余量 1,057**：

| 压点 | 手法 | 省 |
|---|---|---|
| §陷阱 44 里**复述**共享 pitfalls §陷阱 31 的五种损坏形态 + 6 样本回归 | 压缩为一行指针（判据全文已在共享文件，**已断言锚点存在**：`DUPLICATE_HEADING`/`DUPLICATE_SECTION`/`EMPTY_SECTION`/`INTERLEAVED_BODY`/`SUSPECT_ORPHAN`/`6 个样本`/`恒红`/`恒绿` 全部命中） | −522 |
| 「姊妹 `verify_kb.py` 不能当本库验收标准」的**重复说明**（§2c 步已写全） | 压成一行指针 | −153 |
| 第 6b 步的 **markdown 表格**（归一化规则）→ 散文 + 第 6c 步的 404 判读表压缩 | 表格改散文（信息量不变）；404 表保留「三种形态」判据、删掉已在 `upstream-url-form-drift.md` 的现场walkthrough | −585 + −328 |

⚠️ **压点纪律（本轮实践）**：
- 用**锚点提取**（`block(lines, start_anchor, end_anchor)`）从磁盘取旧块，**不手打**；
  锚点用**子串包含**判据，且断言 `len(old) > 500` 防「锚点歧义取错块」。
- 压完必做**三项核验**：代码围栏配平（168 → 168 ✅）/ 标题数不变（113 → 113 ✅）/
  被引用的 reference 全部存在（33 个 ✅，唯一「缺失」是**姊妹库路径**
  `vitepress-v2-alpha-migration.md` = 已知假缺失，姊妹库文件确实在）。
- `check_skill_md_integrity.py` 四问全过 ✅ + `check_heading_dups.py` 无重复 ✅
  + `check_duplicate_blocks.py` exit 0 ✅ + `check_mass_deletion.py` exit 0 ✅。

⭐ **压点时顺手校验「当前值」**（§九之五）：本轮压掉的 §陷阱 44 那段里
`「2026-11-25 重写（姊妹 KB 侧同步）」` 已是**过期时态**（两库 11-25 就已统一，
至今 24 天无变化）⇒ 压掉时同步删掉「重写」措辞，只留判据。

## 六、遗留

**无。** 本轮所有产物（快照、本轮 SKILL.md 瘦身、共享文件比对）均已入库并推送，
`git status --short` 空 + `git ls-files --others --exclude-standard` 空。
