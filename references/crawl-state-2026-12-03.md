# 2026-12-03 爬取快照 —— inexbot-open 944 稳态（IDENTICAL，连续第 7 天逐字节持平）

## 一、爬取结果

| 项 | 值 |
|---|---|
| 索引条目 | **944**（zh=588 / en=178 / kr=178） |
| index.json 字节 | **3,123,265**（与 12-02 / 12-01 / 11-30 / 11-29 / 11-28 **逐字节相同**） |
| 抓取成功 | 944 / 944 |
| **网络抓取次数** | **0**（日志 `✓` 行数 = 0） |
| 耗时 | **5m11.0**（11:01:18 → 11:06:29） |
| `.tmp` 残留 | 无（原子写生效） |
| 姊妹 KB `inexbot` | **562**（持平） |

⇒ **上游零变更**，纯缓存命中。三重判据一致：
① `check_crawl_state.py` verdict = **IDENTICAL**（docs 数 + 字节数双持平）；
② 日志 `✓` 行数 = **0**（零网络请求）；
③ `raw/` 最新 mtime 仍是 **2026-11-27 11:08**（**不是今天**）⇒ 上游不可能动过。

## 二、本轮要点

### ① 🔴 §陷阱 44 第十二次复现 —— 12-02 那轮 `Last run` = `ok` 却有 4 处未入库

本轮第 0 步（**无条件执行**）用 `scripts/check_round_recovery.py` 独立核验：
`git status -sb` 显示 **4 处已跟踪文件被改**：

```
 M SKILL.md                                        ← 版本号 1.47.0 → 1.48.0 + §「import proxy 模块的脚本一律 /usr/bin/python3」
 M references/crawl-state-index.md                 ← 12-02 快照行 + 基线演进（944 稳态 1 次 → 6 次）
 M references/shared-proxy-service-pitfalls.md     ← 陷阱 53 下「/usr/bin/python3」补充段
 M references/trap44-round-by-round.md             ← 12-02 现场（3 处，泄漏全在已跟踪文件上）
```

`git ls-files --others --exclude-standard` = **0** ⇒ 本轮无未跟踪新增物
⇒ **连续第二轮**泄漏全部落在**已跟踪文件**上
⇒ 再次印证 §陷阱 52「版本号一致不能证明没泄漏」。

⇒ **处置**：逐条读 `git diff` 确认**内容全部有效**
（`+` 侧共 67 行；唯二的「奇数反引号」是**成对的 markdown 围栏** `> ``` `，非半截行事故）
⇒ **不重写任何内容** → `git add -A` + commit `8c7119e` + push。

### ② ⚠️ §陷阱 41 / 53 字符预算：**红线状态持续逼近**（98,891 / 100,000）

本轮开跑时 `SKILL.md` = **98,891 字符**，距 `skill_manage patch` 的 **100,000** 硬上限
仅剩 **1,109 字符** ⇒ **已经是红线**（12-02 是 2,196，本轮再吃 1,087）。

成因：12-02 那轮往 SKILL.md 加了「凡 import proxy 模块的脚本一律 `/usr/bin/python3`」
两处说明（约 1,100 字符）。

⇒ **本轮处置**：新快照块**按等长替换**（旧 2,420 字符 → 新 ≈ 同量级），
并把**逐轮明细**继续留在 `references/`（§陷阱 41 的治本纪律不变）：
**SKILL.md 只保留「最新一轮 + 指针」**。

⚠️ **下一轮起必须先做一次增量瘦身**再写快照 —— 余量已不足 1,200 字符，
再加一轮「本轮要点 ⑧」就会顶破。

### ③ ⭐ 共享文件：**第三次命中 §陷阱 49** ⇒ 保留本库，不 cp

`diff_shared_pitfalls.py` 实测：

| | 行数 | 字节 | sha1 |
|---|---|---|---|
| 姊妹 `inexbot` | 3,046 | 155,579 | `3dcd1e222698` |
| 本库 `inexbot-open` | 3,073 | 157,140 | `ef11c03c8347` |

两库均 **53 sections / 118 sub-headings** ⇒ 标题集合完全相同；
unified diff 只有 **3 处视角措辞**（姊妹：「本 KB（`inexbot`）」→ 本库：「姊妹 KB（`inexbot`）…本库同步」）
+ 本库 12-02 新增的「`/usr/bin/python3`」补充段（**28 行，姊妹尚无**）
⇒ §陷阱 49 假分歧 ⇒ **保留本库，不 cp**。

⚠️ **仍逐条核验适用性**（§陷阱 51 纪律）：**陷阱 52 适用**；**陷阱 53 适用且本轮当场命中**
（开跑时 98,891 字符，余量 1,109 ⇒ 红线）。

### ④ 📌 本轮全程零 proxy restart（内容维度 + 代码维度均不需）

| 维度 | 观测 | 判读 |
|---|---|---|
| 内容 | 内存 944 == 磁盘 944（`check_reload_timer.py` 报 `in_sync`） | 已重载，链是活的 ⇒ 不 restart |
| 代码 | `check_proxy_staleness.py`：线上 PID **2016323** 源码 == HEAD `b9def11` | NOT stale ⇒ 不 restart |
| 重载链 | 定时器 tid=**2160911**（2026-12-03 09:08:04 起，age 1.93h），下次重载 **14:08:04** | 链存活 ⇒ 不 restart |

⇒ **未打断姊妹 KB 的探针**（姊妹 e2e PID 2161396 全程在飞）。

### ⑤ ⚠️ 爬取耗时 5m11s（0 抓取）—— 与姊妹 KB 同窗口并发，常态区间

姊妹 KB 的 crawler + e2e 探针本轮与本库同时起跑
⇒ 耗时在历史区间（5m11s ~ 5m35s）内，**无需处置**。

### ⑥ ⭐ e2e 探针按「编排铁律」在轮次最开始起跑（11:01，与爬虫同时）

⇒ 其余离线检查并行完成 ⇒ **未撞工具调用上限**。

### ⑦ 📌 本轮无新增脚本、无新增探针 ⇒ 无「固化了 X 需核验 X 已入库」的新增物

（对照 §陷阱 44 的收尾清单：本轮唯一的 commit 是**补齐 12-02 泄漏**，
不含任何本轮新写的脚本/文档新增物 ⇒ 收尾核验只需 `git status` + `ls-files --others` 两条。）

## 三、标准验证序列结果

| # | 检查 | 结果 | 退出码 |
|---|---|---|---|
| 0 | `check_round_recovery.py` | **FAIL → 4 处未入库 → 已补齐入库**（`8c7119e`） | 1 → 处置后 0 |
| 1 | `check_crawl_state.py` | **IDENTICAL**，944 docs / 3,123,265 bytes | 0 |
| 2 | `check_index_hygiene.py` | 零宽 **0** / 空标题 **0** / 空 snippet 34（上游空目录页）/ 幻影 token 可达 **0** / 旧 API 可达 **0** | 0 |
| 3 | `check_retrieval_chain.py` | **静默降级(==800) = 0**；短正文 4 条 = 伺服报警占位页（61–71 B）；异常 False | 0 |
| 4 | `check_proxy_health.py` | open **944** / 姊妹 **562**，均 `loaded=True`（floor 判据） | 0 |
| 5 | `check_e2e_request.py` | **12/12 全 200**，耗时 **42.1–176.0s**，**无一触到 1860s 边界** | 0 |
| 6 | `check_proxy_env.py --units` | 5 个变量四处 sha12 逐项一致，`HERMES_TIMEOUT` = 1800 ✅ | 0 |
| 6b | `check_url_to_index_key.py` | **94/94** 反查命中，800 字静默降级 = 0 | 0 |
| 6c | `check_citation_links.py` | **60/60 全 200**，404 = 0，网络错误 = 0（cjk 池 586） | 0 |
| 6d | `check_url_forms.py --kb inexbot-open` | **VERDICT: DUAL**（bare 30/30、html 25/30、indexhtml 0/30）⇒ **不改代码** | 0 |
| 7 | `check_proxy_staleness.py` | 线上 PID 2016323 源码 == HEAD `b9def11` → **NOT stale** | 0 |
| 8 | `check_reload_timer.py` | 重载链存活（tid=2160911），内存 944 == 磁盘 944，下次重载 **14:08:04** | 0 |
| 9 | `check_md_reachability.py` | open **944/944**、姊妹 **562/562** 全部可达 | 0 |
| 10 | `check_token_consistency.py` | 两库 token 级不一致均 **0** → PASS | 0 |
| 11 | `check_shared_pitfalls_structure.py` | 两库结构完好（53 sections / 118 sub-headings） | 0 |
| 12 | `test_shared_pitfalls_structure.py` | 完好样本 exit 0 / 损坏样本 exit 1（`DUPLICATE_BLOCK`）→ 全绿 | 0 |

## 四、e2e 探针结果

**12/12 全 200**（42.1–176.0s，无一触到 1860s 边界）⇒ 连续第 **23** 天 502 = 0。

日志：`/tmp/e2e-open-20261203.log`（本 KB 专用文件名，与姊妹的
`/tmp/e2e-inexbot-2026-12-03.log` **不覆盖** ✅）。

## 五、journal 按进程切片（PID 2016323，2026-11-20 11:04:53 起）

| 模式 | 计数 |
|---|---|
| `Unknown key` | **0** |
| HTTP 500 | **0** |
| HTTP 502 | **0** |
| `RELOAD FAILED` | **0** |
| `Traceback` | **0** |
| HTTP 200 | 430 |
| HTTP 404 | 154（**全是外部扫描器**，与本 KB 无关） |

## 六、遗留

- **SKILL.md 字符预算红线**：98,891 / 100,000（余量 1,109）⇒ **下一轮必须先瘦身再写快照**。
- 姊妹 KB 仓库的未提交改动**不在本 skill 职责内**（本轮未代其提交）。
