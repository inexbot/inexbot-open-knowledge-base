# 纳博特开放平台知识库（`inexbot-open`）爬取快照 — 2026-12-05

> 本轮：**944 稳态，IDENTICAL（连续第 9 天逐字节持平）** —— 零网络抓取、零上游变更。
> 本轮主要产出是**上一轮未入库工作的收尾**（§陷阱 44 第十四次复现）+
> **SKILL.md 重复 section 的修复**。

---

## 一、本轮结论速览

| 项 | 值 | 判定 |
|---|---|---|
| index 条目数 | **944**（zh 588 / en 178 / kr 178） | 与 12-04 持平 |
| index.json 字节数 | **3,123,265** | **与 12-04 / 12-03 / 12-02 / 12-01 / 11-30 / 11-29 / 11-28 逐字节相同** |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0） | 全缓存命中 |
| `raw/` 最新 mtime | **2026-11-27 11:08** | 非今天 ⇒ 上游零变更 |
| 爬取耗时 | **5m31.9s**（944/944 成功，失败 0） | 常态区间 |
| proxy 内存 vs 磁盘 | **944 == 944** | 已重载，无须 restart |
| 姊妹 KB `inexbot` | **565**（12-04 为 565） | 持平 |

---

## 二、本轮实测数据

### 2.1 标准验证序列（全绿）

| 步骤 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **[FAIL]** 检出上一轮未入库工作 → 本轮补齐（见 §三） |
| 1 | `check_crawl_state.py` | `IDENTICAL`（944 entries, 3,123,265 bytes） |
| 2 | `check_index_hygiene.py` | 零宽 0 / 空标题 0 / 幻影 token 可达 0 / 旧 API 可达 0 / 空 snippet 34（上游空目录页） |
| 3 | `check_retrieval_chain.py` | 静默降级(==800) **0**；短正文 4 条（伺服报警占位页 61–71 B，上游本来就短）；full hit / 4000 截断均正常 |
| 4 | `check_proxy_health.py` | open **944** / 姊妹 **565**，均 `loaded=True`（floor 判据） |
| 6 | `check_proxy_env.py --units` | 5 变量四处 sha12 逐项一致（`HERMES_TIMEOUT`=1800 ✅） |
| 7 | `check_proxy_staleness.py` | 线上 PID **2164824** 源码 == HEAD `b9def11` → NOT stale，**无需 restart** |
| 8 | `check_reload_timer.py` | 重载链存活（tid 2184621）；**内存 944 == 磁盘 944** → 已重载；下次 **13:21:22** |
| 6b | `check_url_to_index_key.py` | **94/94** 反查命中；静默降级 0；full hit 40 / 4000 截断 54 / no-md 0 |
| 6c | `check_citation_links.py` | **60/60 全 200**，404 = 0，网络错误 0（cjk 池 586） |
| 6d | `check_url_forms.py --kb inexbot-open --sample 40` | **DUAL** ⇒ **不改代码**，保留 `url_suffix` 兼容层（6 条 `.html` 404 全落在**目录页**，本库走裸路径路由 ⇒ 属正常） |
| md 可达性 | `check_md_reachability.py` | open **944/944**、姊妹 **565/565**，unresolved 0 |
| token 级一致性 | `check_token_consistency.py` | 两库各 **0 处不一致** → PASS |
| 共享文件同步 | `diff_shared_pitfalls.py` | **IDENTICAL**（两库 sha1 归一 `475f02b9d1ad`）⇒ **本轮无需 cp** |
| 共享结构 | `check_shared_pitfalls_structure.py` | 两库均 `structure intact`（56 sections / 134 sub-headings / 3285 行）→ PASS |
| 共享回归 | `test_shared_pitfalls_structure.py` | 完好样本 exit 0 / 损坏样本 exit 1 → **两方向全绿** |
| journal（按 PID 2164824 切片） | — | `Unknown key` **0** / HTTP 500 **0** / HTTP 502 **0** / `Traceback` **0**；HTTP 200 = 49 |

### 2.2 e2e 探针

- 探针**按「编排铁律」在轮次最开始起跑**（11:01，与爬虫同时）⇒ 其余离线检查并行完成。
- 日志：`/tmp/e2e-open-20261205.log`（**带 KB 名后缀** ⇒ 与姊妹的 `/tmp/e2e-2026-12-05.log` 不互相覆盖 ✅）。
- 结果：**12/12 全 200**，耗时 37.7–142.5s，**无 4xx/5xx**。
- 姊妹 KB 同窗口亦在跑探针（PID 2185472，日志 `/tmp/e2e-2026-12-05.log`）
  ⇒ 两边并发**未**污染判定；本轮日志文件名**不互相覆盖** ✅。

---

## 三、🔴 §陷阱 44 第十四次在本库复现 —— 本轮处置

**开跑时工作树状态**（`git status -sb` + `git ls-files --others`）：

```
 M SKILL.md                                        ← 上一轮点名但未入库
?? references/shared-file-sync-integrity.md        ← 上一轮点名的新增物，未跟踪
```

⇒ `check_round_recovery.py` 报 **[FAIL]**，与 12-01/12-02 之后的每一轮一样。

### 3.1 处置：核验 → 最小修正 → 入库

按 §陷阱 44 的判据逐项核验（**不重写内容**）：

1. **`SKILL.md` 的 diff**：32 增 / 32 删 ⇒ **配平，无「半截行」事故**（§陷阱 14 的姊妹篇）。
2. **发现真实缺陷**：未入库的 `SKILL.md` 里，
   「姊妹 agent 在我目录里的改动」section **出现了两遍**（第 2183 行与第 2199 行）
   ⇒ **12-04 那轮的 patch 把扩写版「插入」而不是「替换」原版** ⇒ 留下重复块。
   - 处置：删掉扩写版，**保留 HEAD 版**（内容完整），
     再把扩写版独有的 2 句（「合并脚本 `missing=0/lost=0` ≠ 结构完好」+
     「完整判据见 `references/shared-file-sync-integrity.md`」）**贴回**幸存版本
     ⇒ **零知识损失 + 去重**。
3. **未跟踪文件核验**：`references/shared-file-sync-integrity.md`（198 行）**内容完整**
   （结尾「五、本轮（2026-12-04）结论清单」齐全，无截断），
   且其中引用的 4 个文件（`merge_shared_pitfalls.py` / `diff_shared_pitfalls.py` /
   `check_shared_pitfalls_structure.py` / `crawl-state-2026-12-04.md`）**全部存在** ✅
   ⇒ 是有效产物，**只需入库，不需要重写**。
4. **入库**：`git add -A`（**不是** `git add -u` —— 后者漏掉未跟踪文件，§陷阱 44 的机制根源）
   → commit `753dd3c` → SSH push → `merge-base --is-ancestor` 核验 **IN remote** ✅。

### 3.2 附带收益：字符预算回到安全区

去重 + 保留有效内容后，SKILL.md = **99,191 字符**（去重前 99,791 / HEAD 99,228），
**低于 `skill_manage patch` 的 100,000 硬上限**（§陷阱 41 / 陷阱 53），
余量 **809 字符**。⚠️ 余量仍偏小 ⇒ **下一轮仍须先瘦身再写快照**。

---

## 四、本轮「无需处置」清单（避免无谓动作）

| 事项 | 判据 | 结论 |
|---|---|---|
| proxy restart（内容维度） | 内存 944 == 磁盘 944，已重载 | **不需要** |
| proxy restart（代码维度） | `check_proxy_staleness` → NOT stale（源码 == HEAD `b9def11`） | **不需要** |
| 共享文件 cp 同步 | `diff_shared_pitfalls.py` → **IDENTICAL** | **不需要**（本轮首次出现「同步后无需再 cp」） |
| 旧 `04.dev-rt` 死缓存清理 | 不在 index 可达路径 ⇒ 对用户回答无副作用 | **不清理** |
| `--force` 全量重爬 | 增量爬虫已全缓存命中 | **不需要** |

---

## 五、遗留

- **无未入库工作**（`git status --short` 空 / `git ls-files --others` 空 / `merge-base` = IN remote）。
- 姊妹 KB 仓库状态未代为提交（它自己 cron 的职责）。
