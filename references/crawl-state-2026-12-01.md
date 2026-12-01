# 2026-12-01 爬取快照 —— inexbot-open 944 稳态（IDENTICAL，连续第 5 天逐字节持平）

## 一、爬取结果

| 项 | 值 |
|---|---|
| 索引条目 | **944**（zh=588 / en=178 / kr=178） |
| index.json 字节 | **3,123,265**（与 11-30 / 11-29 / 11-28 / 11-27 **逐字节相同**） |
| 抓取成功 | 944 / 944 |
| **网络抓取次数** | **0**（日志 `✓` 行数 = 0） |
| 耗时 | **5m35.2**（11:01:42 → 11:07:17） |
| `.tmp` 残留 | 无（原子写生效） |
| 姊妹 KB `inexbot` | **562**（持平） |

⇒ **上游零变更**，纯缓存命中。三重判据一致：
① `check_crawl_state.py` verdict = **IDENTICAL**（docs 数 + 字节数双持平）；
② 日志 `✓` 行数 = **0**（零网络请求）；
③ `raw/` 最新 mtime 仍是 **2026-11-27 11:08**（**不是今天**）⇒ 上游不可能动过。

## 二、本轮要点

### ① 🔴 §陷阱 44 第十次复现 —— 11-30 那轮 `Last run` = `ok` 却有 4 处未入库

| 轮次 | 未入库处数 | 上一轮 `Last run` |
|---|---|---|
| 11-26 | 1 | `ok` |
| 11-27 | 6 | `error`（429 打断） |
| 11-28 | 3 | **`ok`** |
| 11-29 | 4 | **`ok`** |
| **11-30** | **4** | **`ok`** |

⇒ **连续三轮 `ok` 仍漏**（11-28 / 11-29 / 11-30）⇒ 结构性缺陷确认无疑。
本轮第 0 步用 `scripts/check_round_recovery.py` 独立核验，发现 4 处未入库：
`SKILL.md` / `references/cron-round-recovery-playbook.md` /
`references/shared-proxy-service-pitfalls.md` / `references/shared-pitfalls-applicability.md`（`??`）。

⇒ **处置**：逐条读 diff 确认**内容全部有效**（无半截行事故 —— 每个 hunk 都有完整 `+` 侧，
「不平衡结尾」扫描 0 命中）⇒ **不重写任何内容** → `git add -A` + commit `4a6fd4d` + push。

⚠️ **HTTPS push 撞上 90s 工具超时**（exit 0 但静默无输出）⇒ 按 §陷阱 30 既定判据
**不重试长超时**，直接切 **SSH 传输通道** → **一次成功**（`ec96c9d..4a6fd4d`）。
⇒ 核验：`merge-base --is-ancestor 4a6fd4d refs/remotes/sshcheck/main` = **IN remote** ✅

### ② ⭐ 姊妹共享文件新增「陷阱 52 / 53」⇒ 两库 53 sections 对齐，但**不 cp**

`diff_shared_pitfalls.py` 实测：

| | 行数 | 字节 | sections | sha1 |
|---|---|---|---|---|
| 姊妹 | 3014 | 153,427 | 53 | `563791305aed85db59925bf3ef8a2591f0ba7c3b` |
| 本库 | 3015 | 153,498 | 53 | `5b884bc4532f3054638c9442def84cb004564705` |

unified diff **只有 3 处**，全是**视角措辞**（「本 KB（`inexbot`）」→「姊妹 KB（`inexbot`）…本库同步」）
⇒ **§陷阱 49 的假分歧**（"集合差集非零" ≠ 需要合并）⇒ **本库措辞更准确** ⇒ **保留本库，不 cp**。

⚠️ 但**本库必须核验姊妹新增陷阱的适用性**（§陷阱 51 建立的纪律）：
- **陷阱 52**（「版本号一致不能证明没泄漏」）⇒ **适用**（本库同样是 SKILL.md 版本号 + 多文件改动）✅
- **陷阱 53**（SKILL.md 顶破 100,000 字符上限 ⇒ `skill_manage patch` 被拒）⇒ **适用且本轮已实测命中**：
  开跑时 SKILL.md **97,709 字符**，距上限仅剩 **2,291** ⇒ 见 §三。

⇒ 结构自检两库均 **OK**（53 sections / 118 sub-headings）；
回归测试 **2/2 全绿**（完好文件 exit 0 / 损坏样本 exit 1 且报 DUPLICATE_BLOCK）。

### ③ 📌 本轮全程零 proxy restart

- 内容维度：`check_reload_timer.py` ⇒ **内存 944 == 磁盘 944**（已重载），重载链存活（tid=2132036）
- 代码维度：`check_proxy_staleness.py` ⇒ 线上 PID **2016323** 源码 == HEAD `b9def11` → **NOT stale**
⇒ **不需要 restart**（同 11-18 先例），且**未打断姊妹 KB 的探针**（姊妹 e2e PID 2133106 全程在飞）。

### ④ ⚠️ 爬取耗时 5m35s（0 抓取）

对比 11-30 的 5m08.7 ⇒ 1.07x，属记录的 1.0–1.8x 常态区间（姊妹 KB 同窗口并发）⇒ **无需处置**。

### ⑤ ⭐ e2e 探针按「编排铁律」在轮次最开始起跑

11:00:31 与爬虫同时起 ⇒ 其余离线检查并行完成 ⇒ 未撞工具调用上限。

## 三、⚠️ §陷阱 41 / 53 瘦身（SKILL.md 顶破上限）

开跑时 SKILL.md = **97,709 字符**（距 100,000 上限仅剩 **2,291**）⇒ 属于**红线状态**。

本轮做了**两层**瘦身：

| 动作 | 字符变化 |
|---|---|
| 11-30 的内联「最新一轮」正文 → 12-01 的精简版 + 指针 | 97,709 → 97,867（含新增要点） |
| **§陷阱 44 的逐轮明细**迁出到 `references/trap44-round-by-round.md` | 97,867 → **96,133** |

⇒ **余量从 2,291 恢复到 3,867**。

⭐ **更重要的修复（治本）**：SKILL.md 里那段 §陷阱 44 **每轮都会追加「又复现一次」的统计**
⇒ 那才是**字符预算漏洞的根源**（本轮差点顶破上限）。
⇒ 本轮把**逐轮明细**（表 + 各轮现场细节 + 机制 + 收尾清单 + push 通道处置 + 判读表）
整体迁到 **`references/trap44-round-by-round.md`**，
SKILL.md **只保留可执行的判据** ⇒ **以后每轮不再吃字符预算**。

⇒ 完整正文落在 `references/crawl-state-2026-12-01.md`。

## 四、标准序列结果（全绿）

| 检查 | 结果 |
|---|---|
| `check_round_recovery.py` | 第 0 步发现 4 处未入库 → 已补齐入库（`4a6fd4d`） |
| `check_crawl_state.py` | 944 entries / 3,123,265 bytes / **IDENTICAL** |
| `check_index_hygiene.py` | 零宽 0、空标题 0、幻影 token 可达 0、旧 API 可达 0 |
| `check_retrieval_chain.py` | **静默降级 ==800 = 0**；短正文 4 条 = 伺服报警占位页 61–71 B（上游本来就短） |
| `check_proxy_health.py` | open **944** / 姊妹 **562**，均 `loaded=True`（floor 判据） |
| `check_proxy_env.py --units` | 5 个变量四处 sha12 逐项一致，`HERMES_TIMEOUT` = 1800 ✅ |
| `check_proxy_staleness.py` | NOT stale，无需 restart |
| `check_reload_timer.py` | 重载链存活；内存 944 == 磁盘 944 → 已重载，下次 **12:07:32** |
| `check_md_reachability.py` | 本库 **944/944** + 姊妹 **562/562** 全部可达 |
| `check_token_consistency.py` | **PASS**（两库各 0 处不一致） |
| `check_url_to_index_key.py` | **94/94** 反查命中，无 800 字静默降级 |
| `check_citation_links.py` | 实网 **60/60 全 200**，404 = 0 |
| `diff_shared_pitfalls.py` | 53 sections 对齐；diff 仅 3 处措辞（§陷阱 49 假分歧）⇒ 保留本库 |
| `check_shared_pitfalls_structure.py` | 两库均 OK（53 sections / 118 sub-headings） |
| `test_shared_pitfalls_structure.py` | **2/2 全绿** |
| `check_e2e_request.py` | **12/12 全 200**（见 §五） |

## 五、e2e 端到端探针（12/12 全 200）

日志：`/tmp/e2e-open-20261201.log`（**带 KB 名后缀** ⇒ 与姊妹的 `/tmp/e2e-2026-12-01.log` 不互相覆盖 ✅）

| 查询 | 次数 | 结果 | 耗时 |
|---|---|---|---|
| `C1102 控制器 通讯接口 有哪些` | 4 | **全 200** | 99.2 / 55.0 / 57.6 / 50.5s |
| `冲压工艺 手册 参数设置` | 4 | **全 200** | 81.1 / 101.6 / 40.6 / 54.0s |
| `示教器 操作手册 功能说明` | 4 | **全 200** | 136.6 / 88.5 / 100.3 / 86.6s |

⇒ **12/12 全 200**，**0 个 500/502**；耗时 **40.6–136.6s**，**无一触到 300s 边界**
⇒ 连续第 **27** 天 **502 = 0**（自 11-05 修复 `HERMES_TIMEOUT=1800` 以来持续）。

## 六、journal 按进程切片（PID 2016323，11-20 11:04:53 起）

`Unknown key` = 0 / HTTP 500 = **0** / HTTP 502 = **0** / `RELOAD FAILED` = 0 / `Traceback` = **0**；
HTTP 200 = 372 / 404 = 149（**全是外部扫描器**，非本库页面）。

## 七、遗留

- **本库：无**（工作树干净、无未跟踪、报告点名的 4 个新增物逐个 `git cat-file -e HEAD:<f>` 全 OK）。
- **姊妹 KB**：其工作树状态由它自己的 cron 负责，本 skill 不代提交。
