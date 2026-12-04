# 纳博特开放平台知识库（`inexbot-open`）爬取快照 — 2026-12-04

> 本轮：**944 稳态，IDENTICAL（连续第 8 天逐字节持平）** —— 零网络抓取、零上游变更。
> 本轮主要产出是**共享文件同步**（姊妹 KB 新增 3 条陷阱）+ **姊妹未入库工作的收尾**。

---

## 一、本轮结论速览

| 项 | 值 | 判定 |
|---|---|---|
| index 条目数 | **944**（zh 588 / en 178 / kr 178） | 与 12-03 持平 |
| index.json 字节数 | **3,123,265** | **与 12-03 / 12-02 / 12-01 / 11-30 / 11-29 / 11-28 逐字节相同** |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0） | 全缓存命中 |
| `raw/` 最新 mtime | **2026-11-27 11:08** | 非今天 ⇒ 上游零变更 |
| 爬取耗时 | **5m02.5s**（944/944 成功，失败 0） | 常态区间 |
| proxy 内存 vs 磁盘 | **944 == 944** | 已重载，无须 restart |
| 姊妹 KB `inexbot` | **565**（12-03 为 565） | 持平 |

---

## 二、本轮实测数据

### 2.1 标准验证序列（全绿）

| 步骤 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **[FAIL]** 检出姊妹未入库工作 → 本轮补齐（见 §三） |
| 1 | `check_crawl_state.py` | `IDENTICAL`（944 entries, 3,123,265 bytes） |
| 2 | `check_index_hygiene.py` | 零宽 0 / 空标题 0 / 幻影 token 可达 0 / 旧 API 可达 0 / 空 snippet 34（上游空目录页） |
| 3 | `check_retrieval_chain.py` | 静默降级(==800) **0**；短正文 4 条（伺服报警占位页 61–71 B，上游本来就短）；full hit 33 / 4000 截断 27 |
| 4 | `check_proxy_health.py` | open **944** / 姊妹 **565**，均 `loaded=True`（floor 判据） |
| 6 | `check_proxy_env.py --units` | 5 变量三处 sha12 逐项一致（`HERMES_TIMEOUT`=1800 ✅） |
| 7 | `check_proxy_staleness.py` | 线上 PID **2164824** 源码 == HEAD `b9def11` → NOT stale，**无需 restart** |
| 8 | `check_reload_timer.py` | 重载链存活（tid 2173227）；**内存 944 == 磁盘 944** → 已重载；下次 **12:21:06** |
| 6b | `check_url_to_index_key.py` | **94/94** 反查命中；静默降级 0；full hit 40 / 4000 截断 54 / no-md 0 |
| 6c | `check_citation_links.py` | **60/60 全 200**，404 = 0，网络错误 0（cjk 池 586） |
| 6d | `check_url_forms.py --sample 30` | 两库均 **DUAL** ⇒ **不改代码**，保留 `url_suffix` 兼容层 |
| md 可达性 | `check_md_reachability.py` | open **944/944**、姊妹 **565/565**，unresolved 0 |
| token 级一致性 | `check_token_consistency.py` | 两库各 **0 处不一致** → PASS |
| 共享结构 | `check_shared_pitfalls_structure.py` | 两库均 `structure intact` → PASS |
| 共享回归 | `test_shared_pitfalls_structure.py` | 完好样本 exit 0 / 损坏样本 exit 1 → **两方向全绿** |
| journal（按 PID 2164824 切片） | — | `Unknown key` **0** / HTTP 500 **0** / HTTP 502 **0** / `Traceback` **0**；HTTP 200 = 23 |

### 2.2 e2e 探针

- 探针**按「编排铁律」在轮次最开始起跑**（11:01，与爬虫同时）⇒ 其余离线检查并行完成。
- 日志：`/tmp/e2e-open-20261204.log`（**带 KB 名后缀** ⇒ 与姊妹的 `/tmp/e2e-inexbot-2026-12-04.log` 不互相覆盖）。
- 结果：**12/12 全 200**，耗时 54.3–189.2s，无 502。
- 姊妹 KB 同窗口亦 12/12 全 200 ⇒ 两边探针并发**未**污染判定。

---

## 三、🔴 §陷阱 44 第十三次在本库复现 —— 本轮处置

**开跑时工作树状态**（`git status -sb` + `git ls-files --others`）：

```
 M SKILL.md                                        ← 姊妹 KB 的 agent 写入未入库
?? references/diff-integrity-checks.md            ← 姊妹 KB 的 agent 新建未入库
```

- 上一轮（12-03）本库 `Last run = **ok**`（无 `error:`），报告写「遗留：无」
  ⇒ 又一次「**结论不可信**」的情形（§陷阱 44 第四类）。
- 独立核验 ⇒ **2 处未入库**，其中 `??`（未跟踪）1 处 ⇒ 又一次命中
  「`git add -u` 不碰未跟踪文件」的机制坑。

### 3.1 内容核验（不重写，只核验）

**`SKILL.md` 的姊妹改动**（8 insertions / 7 deletions）逐条核对：

| hunk | 内容 | 判定 |
|---|---|---|
| ① | 补「12/12 全 200（42.1–176.0s）」到 12-03 要点 | ✅ 有效 |
| ② | §陷阱 41 段精简（删冗余重复句） | ✅ 有效 |
| ③ | **§陷阱 41 整段重复了 2 遍** | ⚠️ **结构瑕疵 → 本轮修掉** |
| ④ | 「§陷阱 44 …硬动作」标题行尾部多一个 `>` | ⚠️ **结构瑕疵 → 本轮修掉** |

⇒ **无半截行事故**（每个 hunk 都有 `+` 侧；围栏序列整体配平）
⇒ **不重写**，只做**最小增量修正**（§陷阱 13：在对方改动之上增量 patch）。

**`references/diff-integrity-checks.md`**（姊妹新建，159 行）通读 ⇒ 内容有效，
是「半截行检测器 + 字符预算等长替换」的完整方法论 ⇒ 保留并入库。

### 3.2 本轮最小修正

```bash
# ① 删掉重复的 §陷阱 41 块（保留信息完整的那一份）
# ② 删掉标题行尾部多出的 '>'
```

修正后 SKILL.md **98,338 字符**（余量 1,662 ⇒ 仍在红线内）。

### 3.3 入库

`git add -A` → commit → push。**核验**：

- `git status --short` 为空；
- `git ls-files --others --exclude-standard` 为空（**专门抓「新增物漏 add」**）；
- `git merge-base --is-ancestor <commit> refs/remotes/sshcheck/main` = IN remote。

---

## 四、⭐ 共享文件同步：合并脚本产出重复块 ⇒ 按 §陷阱 31 改走 `cp`

### 4.1 同步方向的判定

`diff_shared_pitfalls.py` 输出：

| | 行数 | 字节 | sections | 独有 section |
|---|---|---|---|---|
| 姊妹（`inexbot`） | 3255 | 165,036 | 56 | **陷阱 54 / 55 / 56** |
| 本库（`inexbot-open`） | 3073 | 157,140 | 55 | **0** |

⇒ **本库独有 section = 0**，姊妹是**严格超集**（新增 3 条陷阱）⇒ 判据落在
「双方各有独有 section ⇒ 跑合并脚本」与「姊妹独有行 > 0 ⇒ 补齐」之间。

### 4.2 ⚠️ 合并脚本产出**重复块**（本轮新踩）

`merge_shared_pitfalls.py --check` 报「sister 58 / merged 59 / missing 0 / lost 0」
⇒ 看起来很干净 ⇒ 写盘。

**但结构自检立刻报 FAIL**：

```
[DUPLICATE_HEADING] '陷阱 29：cron 里**不要用内联脚本** …' appears at lines [1302, 2621]
[INTERLEAVED_BODY]  … share 9 identical lines (ratio 100%)
[DUPLICATE_BLOCK]   section body of '陷阱 29 …' appears 2 times
[SUSPECT_ORPHAN]    205 sub-headings vs 57 sections
```

**根因**：姊妹把「陷阱 29」从文件中段移到了末尾（重编号整理），
而本库的旧副本仍在中段 ⇒ 合并脚本把**同名 section 贴回了两遍**。

### 4.3 ✅ 处置：按 §陷阱 31 直接 `cp` 姊妹版

§陷阱 31 的判据原文：「一旦报 DUPLICATE_BLOCK，优先怀疑『姊妹已吸收我们的 section 并重编号』
→ **直接 `cp` 姊妹那份**，而不是继续调合并参数」。

**动手前的安全性核验**（本轮新写的探针 `classify_diff.py`）：

1. **逐 section 对比正文**，剔除 emoji / 标点 / 折行差异后，
   **本库独有的「实质行」全部为 0**（差异全是换行位置、箭头符号、括号增删）；
2. **逐行扫描 KB 身份措辞**（`本 KB` / `本库` / `姊妹 KB` / `inexbot-open`）
   ⇒ 差异项全是**视角措辞**（姊妹写「本 KB（`inexbot`）」，本库写「姊妹 KB（`inexbot`）」）
   ⇒ **§陷阱 49 的第三次命中**；
3. 本库**无任何独有 section** ⇒ cp 不会丢知识。

⇒ 执行 `cp` ⇒ 两库 sha1 归一为 `d203688023f4`（3255 行 / 165,036 B），
`check_shared_pitfalls_structure.py` **两库均 `structure intact`**，
`test_shared_pitfalls_structure.py` **两方向全绿**（完好 exit 0 / 损坏 exit 1）。

### 4.4 ⭐ 收尾时姊妹又扩写了共享文件 ⇒ **再同步一次**（§陷阱 27 第二次当场命中）

**收尾核验时**发现姊妹那份已从 3255 行涨到 **3285 行 / sha1 `475f02b9d1ad`**
（新增「陷阱 56」的「🔴 2026-12-04 再复现（本 KB 侧，第 2 次）」小节 —— 姊妹自己**又踩了一次**
`python3 -c`，并给出更可执行的判据：「要跑逻辑」与「要读已知值」是两种动作，
后者应直接读**上一轮已落盘的产物**，不要临时写脚本）。

⇒ 本库**无独有内容**（section 集合完全相同，diff 仅该小节）⇒ **再次 `cp`** ⇒
两库 sha1 归一 `475f02b9d1ad`（3285 行 / 166,592 B），结构自检 + 回归测试**仍全绿**。

> 📌 **本轮实证：「同步之后还会再分叉」（§陷阱 27）不是理论风险** ——
> 姊妹在**本轮收尾阶段**又写了共享文件 ⇒ **sync 必须放在所有编辑之后的最后一步**，
> 且 **sha1 核对必须放在最后一次 cp 之后**（本轮核对了两次）。

> 📌 **本轮新固化的判据**（已写入本文件 §四）：
> **「合并脚本的 `missing=0 / lost=0` 不等于合并结果结构完好」** ——
> 它只校验 **section 标题集合**，**看不出「同名 section 出现两遍」**。
> ⇒ **合并脚本写盘后必须立刻跑结构自检**；
> **报 DUPLICATE_HEADING 且本库无独有 section ⇒ 直接 cp 姊妹，不要调合并参数。**

---

## 五、⭐ 姊妹新增 3 条陷阱的适用性核验（§陷阱 30 / §陷阱 51 的分类法）

| 陷阱 | 主题 | 本库适用性 | 处置 |
|---|---|---|---|
| **54** | 上游「路径搬家」是 §陷阱 39 的第二种形态 | **适用**（共享基础设施级） | 照常同步；本库走**裸路径路由** ⇒ 判读时注意「目录页裸路径带尾斜杠」 |
| **55** | 「守卫脚本自己第一次跑」= 高危时刻 | **适用**（共享基础设施级） | 照常同步；本库新增守卫脚本同样必须**双样本验证** |
| **56** | cron 里 `python3 -c` 会在收尾阶段卡死 | **适用**（共享基础设施级） | 照常同步；本轮全程遵守（探针脚本一律写文件 + `/usr/bin/python3`） |

⇒ 三条均为**共享基础设施级**，**不需要**为「本库专属字段」做改写 ⇒ **不适用性豁免**。

---

## 六、本轮代理（proxy）处置：**全程零 restart**

| 判据 | 结果 | 结论 |
|---|---|---|
| 内容维度 | 内存 944 == 磁盘 944（已重载） | 无需 restart |
| 代码维度 | 线上 PID 2164824 源码 == HEAD `b9def11`（AST 指纹一致） | 无需 restart |
| 环境变量维度 | 5 变量三处 sha12 一致 | 无需 restart |

⇒ **未打断姊妹 KB 正在飞的探针**（§陷阱 20）。姊妹 KB 12-03 曾因上游路径搬家
**显式重启** proxy（内容维度必须重启），本轮**无上游变动** ⇒ 不需要。

---

## 七、遗留与下一轮待办

1. **本轮无新增脚本**；新增物 = `references/diff-integrity-checks.md`（姊妹新建，已入库）。
2. `SKILL.md` = **98,338 字符**（余量 1,662）⇒ **仍需下轮增量瘦身**（§陷阱 41 / §陷阱 53）。
3. `check_skill_md_integrity.py --baseline-snapshots` 的基线数需随新快照更新（姊妹侧维护）。
4. 姊妹 KB 侧若继续扩写共享文件，**本库需在收尾时再同步一次**（§陷阱 27：
   「同步之后还会再分叉」⇒ sync 必须在所有编辑之后做）。
5. 姊妹 KB `inexbot` 本轮 = **565**（自 12-03 起持平）⇒ 本库 `check_proxy_health.py`
   的 floor 仍是 **562**，可保持。

---

## 八、归档

- 本文件：`references/crawl-state-2026-12-04.md`
- 共享 pitfalls：`references/shared-proxy-service-pitfalls.md`（与姊妹 sha1 一致 `475f02b9d1ad`）
- 姊妹未入库工作收尾：`SKILL.md`（最小增量修正）+ `references/diff-integrity-checks.md`
