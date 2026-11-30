# 2026-11-30 爬取快照 —— inexbot-open 944 稳态（IDENTICAL，连续第 4 天逐字节持平）

## 一、爬取结果

| 项 | 值 |
|---|---|
| 索引条目 | **944**（zh=588 / en=178 / kr=178） |
| index.json 字节 | **3,123,265**（与 11-29 / 11-28 / 11-27 **逐字节相同**） |
| 抓取成功 | 944 / 944 |
| **网络抓取次数** | **0**（日志 `✓` 行数 = 0；`raw/` 与 `md/` 今日改动均为 0） |
| 耗时 | **5m08.7**（11-00:38 → 11-05:47） |
| `.tmp` 残留 | 无（原子写生效） |
| 姊妹 KB `inexbot` | **562**（持平） |

⇒ **上游零变更**，纯缓存命中。判定依据：`check_crawl_state.py` verdict = **IDENTICAL**
（docs 数与字节数双持平），且 `raw/` 今日无任何文件被写入 ⇒ 上游不可能动过。

## 二、本轮要点

### ① 🔴 §陷阱 44 第九次在本库复现 —— 11-29 那轮 `Last run` = `ok` 却有 4 处未入库

| 轮次 | 未入库处数 | 上一轮 `Last run` |
|---|---|---|
| 11-25 | 7 | `error`（429 打断） |
| 11-26 | 1 | `ok` |
| 11-27 | 6 | `error`（429 打断） |
| 11-28 | 3 | **`ok`** |
| 11-29 | **4** | **`ok`** |

⇒ **「没被打断 ≠ 工作已入库」再添两条实证**（连续两轮 `ok` 却都漏）。
本轮第 0 步用 `scripts/check_round_recovery.py` 独立核验（**不轻信上一轮报告正文**），
发现 4 处未入库：`SKILL.md` / `references/cron-completion-discipline.md` /
`references/cron-round-recovery-playbook.md` / `references/proxy-health-baseline-semantics.md`。

⇒ **处置**：逐条读 diff 确认**内容全部有效**（无「半截行」事故 —— 每个 hunk 都有完整 `+` 侧）
⇒ **不重写任何内容** → `git add -A` + commit `03cf62f` + push。

### ② ⭐ 姊妹 KB 共享文件新增「陷阱 51」⇒ 纯追加 ⇒ 直接 cp 覆盖

`diff_shared_pitfalls.py` 判定：
- 姊妹 **2870 行 / 51 sections**，本库 **2797 行 / 50 sections**
- **ONLY IN SISTER = 1**（陷阱 51：`refresh_drift.py` 重建索引时丢掉 `url_suffix`）
- **ONLY IN OURS = 0**（本库无独有 section）
- 51 个共有 section 中**只有陷阱 50 的正文不同**，差异仅是姊妹多了一个 `---` 分隔符

⇒ **本库是姊妹的严格子集** ⇒ 按「姊妹独有行 = 0 ⇒ 直接 cp 覆盖」的判定规则
（姊妹有 1 个独有 section ⇒ cp 方向成立），**cp 覆盖后两库 sha1 归一为
`769d3fe0f5c792be74dae0f0d1463fb7d323c30f`**。

⚠️ **陷阱 51 对本库不适用**（已核实，非「照抄即可」）：
- 该陷阱讲的是**姊妹 KB 的 `refresh_drift.py`** 重建索引时丢掉 `url_suffix` 字段；
- **本库没有 `refresh_drift.py`**（`scripts/` 下不存在该脚本）；
- 本库 proxy 侧 `url_suffix_mode: "none"`（裸路径路由），
  且 `index.json` 里 **`url_suffix` 字段出现次数 = 0** ⇒ 本库根本没有这个字段可丢。

⇒ **共享文件是「共享的踩坑知识」，不是「共享的可执行状态」** ——
陷阱正文对姊妹成立，对本库可能不适用，**落地前必须逐条核实适用性**。

### ③ 📌 本轮全程零 proxy restart（三条判据全绿）

| 维度 | 判据 | 结果 |
|---|---|---|
| 内容 | `check_reload_timer.py` | **内存 944 == 磁盘 944** ⇒ 已重载 ⇒ 无需 restart |
| 代码 | `check_proxy_staleness.py` | 线上 PID **2016323** 源码 == HEAD `b9def11` ⇒ **NOT stale** |
| 环境 | `check_proxy_env.py --units` | 5 个变量在「线上 environ / 代码默认值 / `/etc` unit / repo unit」四处 sha12 **逐项一致**（`HERMES_TIMEOUT` = 1800 ✅） |

⇒ 与 11-18 先例一致：**零变化轮次不做无谓 restart**（收益为零、风险为正 ——
会打断姊妹 KB 正在飞的探针）。

### ④ ⚠️ 爬取耗时 5m09s（0 抓取）—— 与姊妹 KB 同窗口并发

姊妹 KB 的 crawler（PID 2124211）与姊妹 e2e 探针（PID 2123791）本轮同时在飞，
两库并发压同一个 gateway。本库 5m09s vs 11-29 的 5m57s、近期稳态 ~3m20s
⇒ 属记录的 **1.0–1.8x 常态区间**，**无需处置**。

### ⑤ ⭐ e2e 探针按「编排铁律」在轮次最开始起跑 —— **12/12 全 200**

本轮 **11:00:31 启动爬虫**、**11:00:31 同时起跑 e2e 探针**（不是序列第 5 步），
⇒ 其余全部离线检查在探针飞行期间并行完成 ⇒ 未撞工具调用上限。

探针结果（3 个查询 × 4 次 = 12 次）：

| 查询 | 4 次耗时 | 状态码 |
|---|---|---|
| `C1102 控制器 通讯接口 有哪些` | 71.6 / 50.5 / 53.0 / 71.4s | **全 200** |
| `冲压工艺 手册 参数设置` | 65.2 / 75.0 / 84.9 / 88.5s | **全 200** |
| `示教器 操作手册 功能说明` | 122.3 / 115.2 / 142.4 / 107.0s | **全 200** |

⇒ **SUMMARY: 12/12 succeeded**，总耗时 **50.5–142.4s**，
**无一触到 300s 边界**，**无 500 / 无 502 / 无 000**。
（timeout 类故障是随机的 ⇒ 单次通过不作数 ⇒ 每查询打 4 次，本轮 12/12 全过。）
姊妹 KB 探针日志用 `/tmp/e2e-2026-11-30.log`、本 KB 用 `/tmp/e2e-open-20261130.log`
⇒ **本轮无互相覆盖** ✅（且本 KB 日志文件名带库名 + 日期，与姊妹不同）。

### ⑥ ⚠️ §陷阱 41 瘦身（SKILL.md 逼近 100,000 字符上限）

本轮开跑时 SKILL.md **96,929 字符 / 156,800 字节 / 2,427 行**（距上限仅剩 **3,071**）。
本轮把 11-29 的内联快照正文换成 11-30 的精简版 ⇒ **继续保持每轮增量瘦身**。

## 三、标准验证序列（本轮结果）

| # | 检查 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | ❌ exit 1 —— **发现 4 处未入库**（本轮补做） |
| 1 | `check_crawl_state.py` | ✅ IDENTICAL，944 entries / 3,123,265 bytes |
| 2 | `check_index_hygiene.py` | ✅ 零宽 0 / 空标题 0 / 空 snippet 34（上游空目录页）/ 幻影 token 可达 0 / 旧 API 可达 0 |
| 3 | `check_retrieval_chain.py` | ✅ **静默降级 ==800 = 0**；短正文 4 条 = 伺服报警占位页 61–71 B（上游本来就短） |
| 4 | `check_proxy_health.py` | ✅ open **944** / 姊妹 **562**，均 loaded=True（floor 判据） |
| 5 | `check_e2e_request.py` | ✅ **12/12 全 200**（50.5–142.4s，无一触到 300s 边界，无 500/502） |
| 6 | `check_proxy_env.py --units` | ✅ 四处 sha12 逐项一致 |
| 7 | `check_proxy_staleness.py` | ✅ NOT stale，无需 restart |
| 8 | `check_reload_timer.py` | ✅ 重载链存活（tid=2122281）；内存 944 == 磁盘 944；下次重载 **11:07:16** |
| 6b | `check_url_to_index_key.py` | ✅ **94/94** 命中；静默降级 0；无 md 查找失败 |
| 6c | `check_citation_links.py` | ✅ **60/60 全 200**（cjk 池 586） |
| 6d | `check_md_reachability.py` | ✅ open **944/944** + 姊妹 **562/562** |
| — | `check_token_consistency.py` | ✅ PASS（两库各 **0** 处 token 级不一致） |
| — | `check_shared_pitfalls_structure.py` | ✅ PASS（两库均 51 sections / 结构完好） |
| — | `test_shared_pitfalls_structure.py` | ✅ 完好样本 exit 0 + 损坏样本 exit 1（**两方向全绿**） |

### journal 按进程切片（PID 2016323，启动于 11-20 11:04:53）

`Unknown key` = **0** / HTTP 500 = **0** / HTTP 502 = **0** /
`RELOAD FAILED` = **0** / `Traceback` = **0**
HTTP 200 = **335** / HTTP 404 = **147**（**全是外部扫描器**，与 KB 无关）。

## 四、遗留与待办

- **无技术遗留**：KB 索引、检索链路、proxy 服务、重载链、共享文件结构全部健康。
- **本轮已完成并入库**：`03cf62f`（11-29 遗留的 4 处未入库 + 共享文件陷阱 51 同步）。
- **姊妹 KB 仓库 / proxy 仓库本轮均干净**（`## main...origin/main`，无未提交改动）。

## 五、本轮新增物（须逐个核验已入库）

| 文件 | 状态 |
|---|---|
| `references/crawl-state-2026-11-30.md` | 本轮新增（须在 `git log` 中可查） |
| `SKILL.md`（11-30 精简快照 + 瘦身） | 本轮修改 |
| `references/crawl-state-index.md`（追加 11-30 行） | 本轮修改 |
| `references/shared-proxy-service-pitfalls.md`（陷阱 51） | 本轮同步（姊妹 cp 覆盖） |
