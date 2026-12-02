# 2026-12-02 爬取快照 —— inexbot-open 944 稳态（IDENTICAL，连续第 6 天逐字节持平）

## 一、爬取结果

| 项 | 值 |
|---|---|
| 索引条目 | **944**（zh=588 / en=178 / kr=178） |
| index.json 字节 | **3,123,265**（与 12-01 / 11-30 / 11-29 / 11-28 **逐字节相同**） |
| 抓取成功 | 944 / 944 |
| **网络抓取次数** | **0**（日志 `✓` 行数 = 0） |
| 耗时 | **5m16.1**（11:00:54 → 11:06:10） |
| `.tmp` 残留 | 无（原子写生效） |
| 姊妹 KB `inexbot` | **562**（持平） |

⇒ **上游零变更**，纯缓存命中。三重判据一致：
① `check_crawl_state.py` verdict = **IDENTICAL**（docs 数 + 字节数双持平）；
② 日志 `✓` 行数 = **0**（零网络请求）；
③ `raw/` 最新 mtime 仍是 **2026-11-27 11:08**（**不是今天**）⇒ 上游不可能动过。

## 二、本轮要点

### ① 🔴 §陷阱 44 第十一次复现 —— 12-01 那轮 `Last run` = `ok` 却有 3 处未入库

本轮第 0 步（**无条件执行**）用 `scripts/check_round_recovery.py` 独立核验：
`git status -sb` 显示 **3 处已跟踪文件被改**：

```
 M SKILL.md                                        ← 版本号 1.45.0 → 1.46.0 + §陷阱 41 治本段
 M references/cron-round-recovery-playbook.md      ← 新增「版本号一致 ≠ 没泄漏」判据段
 M references/shared-proxy-service-pitfalls.md      ← 新增陷阱 53「主动瘦身」实测补充
```

`git ls-files --others --exclude-standard` = **0**（本轮无未跟踪新增物 ——
与 11-30/11-26 那轮不同，泄漏全部落在**已跟踪文件**上，
⇒ 又一次印证 §陷阱 52「版本号一致不能证明没泄漏」）。

⇒ **处置**：逐条读 `git diff` 确认**内容全部有效**
（无半截行事故 —— 每个 hunk 都有完整 `+` 侧；`+` 侧短行全部是 markdown 引用符 `>`，
无「只有 `-` 没有 `+`」的段落前半截）⇒ **不重写任何内容**
→ `git add -A` + commit `0773e40` + push。

⚠️ **本轮 HTTPS push 正常**（`timeout 100` → `660c2ad..0773e40  main -> main`），
未复现 12-01 的「exit 0 但输出全空」静默超时
⇒ 再次印证 §陷阱 30 的判据不变：**push 后必须查远端**
（`merge-base --is-ancestor` → **IN remote** ✅），不能因为 exit 0 就当成功。

### ② ⭐ 共享文件：两库 53 sections 对齐，diff 仅视角措辞 ⇒ 保留本库（§陷阱 49 第二次命中）

`diff_shared_pitfalls.py` 实测：

| | 行数 | 字节 | sha1 |
|---|---|---|---|
| 姊妹 `inexbot` | 3,046 | 155,579 | `3dcd1e222698` |
| 本库 `inexbot-open` | 3,047 | 155,671 | `204683bd46e2` |

两库均 **53 sections / 118 sub-headings** ⇒ 标题集合完全相同；
unified diff **仅 3 处**，全部是**视角措辞**
（「本 KB（`inexbot`）」→「姊妹 KB（`inexbot`）…本库同步」）⇒ §陷阱 49 假分歧
⇒ **保留本库，不 cp**。

⚠️ **仍逐条核验适用性**（§陷阱 51 纪律）：**陷阱 52 适用**（本库同样是
「SKILL.md 版本号 + 多文件改动」）；**陷阱 53 适用且本轮当场命中** ——
开跑时 `wc -m SKILL.md` = **97,804 字符**（距 100,000 上限仅剩 **2,196**）⇒ 红线状态。
⇒ 本轮新增文档时**必须**同步做增量瘦身，不等撞墙。

### ③ 📌 本轮全程零 proxy restart（内容维度 + 代码维度均不需）

| 维度 | 观测 | 判读 |
|---|---|---|
| 内容 | 内存 944 == 磁盘 944（`check_reload_timer.py` 报 `in_sync`） | 已重载，链是活的 ⇒ 不 restart |
| 代码 | `check_proxy_staleness.py`：线上 PID **2016323** 源码 == HEAD `b9def11` | NOT stale ⇒ 不 restart |
| 重载链 | 定时器 tid=2150755（2026-12-02 08:07:47 起，age 2.90h），下次重载 **13:07:47** | 链存活 ⇒ 不 restart |

⇒ **未打断姊妹 KB 的探针**（姊妹 e2e PID 2151694 全程在飞）。

### ④ ⚠️ 爬取耗时 5m16s（0 抓取）—— 与姊妹 KB 同窗口并发，1.07x，常态区间

姊妹 KB 的 crawler（PID 2151772）本轮与本库同时起跑
⇒ 耗时在历史区间（5m16s ~ 5m35s）内，**无需处置**。

### ⑤ ⭐ e2e 探针按「编排铁律」在轮次最开始起跑（11:00:53，与爬虫同时）

⇒ 其余离线检查并行完成 ⇒ **未撞工具调用上限**。

## 三、标准验证序列结果（全部零网络/秒级，除显式标注）

| # | 检查 | 结果 | 退出码 |
|---|---|---|---|
| 0 | `check_round_recovery.py` | **FAIL → 3 处未入库 → 已补齐入库**（`0773e40`，IN remote ✅） | 1 → 处置后 0 |
| 1 | `check_crawl_state.py` | **IDENTICAL**，944 docs / 3,123,265 bytes | 0 |
| 2 | `check_index_hygiene.py` | 零宽 **0** / 空标题 **0** / 空 snippet 34（上游空目录页）/ 幻影 token 可达 **0** / 旧 API 可达 **0** | 0 |
| 3 | `check_retrieval_chain.py` | **静默降级(==800) = 0**；短正文 4 条 = 伺服报警占位页（61–71 B，上游本来就短）；异常 False | 0 |
| 4 | `check_proxy_health.py` | open **944** / 姊妹 **562**，均 `loaded=True`（floor 判据） | 0 |
| 5 | `check_e2e_request.py` | **12/12 全 200**，耗时 **45.1–175.6s**，**无一触到 1860s 边界** | 0 |
| 6 | `check_proxy_env.py --units` | 5 个变量四处 sha12 逐项一致，`HERMES_TIMEOUT` = 1800 ✅ | 0 |
| 6b | `check_url_to_index_key.py` | **94/94** 反查命中，800 字静默降级 = 0 | 0 |
| 6c | `check_citation_links.py` | **60/60 全 200**，404 = 0，网络错误 = 0（cjk 池 586） | 0 |
| 6d | `check_url_forms.py --kb inexbot-open` | **VERDICT: DUAL**（bare 30/30、html 25/30、indexhtml 0/30）⇒ **不改代码**，保留 `url_suffix` 兼容层 | 0 |
| 7 | `check_proxy_staleness.py` | 线上 PID 2016323 源码 == HEAD `b9def11` → **NOT stale** | 0 |
| 8 | `check_reload_timer.py` | 重载链存活（tid=2150755），内存 944 == 磁盘 944，下次重载 **13:07:47** | 0 |
| 9 | `check_md_reachability.py` | open **944/944**、姊妹 **562/562** 全部可达 | 0 |
| 10 | `check_token_consistency.py` | 两库各 **0 处** token 级不一致 → **PASS** | 0 |
| 11 | `check_shared_pitfalls_structure.py` | 两库均 `[OK] structure intact`（53 sections） | 0 |
| 12 | `test_shared_pitfalls_structure.py` | 回归两方向全绿（完好文件 exit 0 / 损坏样本 exit 1 报 DUPLICATE_BLOCK） | 0 |

### journal 按进程切片（PID 2016323，since 2026-11-20 11:04:53）

`Unknown key` = **0** / HTTP 500 = **0** / HTTP 502 = **0** /
`RELOAD FAILED` = **0** / `Traceback` = **0**；
HTTP 200 = **417**（探针跑完后从 393 增至 417 ⇒ 12 次 e2e 请求全部计入）/ HTTP 404 = **153**（**全是外部扫描器**，无 KB 相关 404）。
全量历史 HTTP 500 = 606、502 = 28 —— **均为几十次进程重启前的老账**，非本轮故障。

### e2e 探针日志

本 KB：`/tmp/e2e-open-20261202.log`；姊妹 KB：`/tmp/e2e-*.log`
⇒ **本轮无互相覆盖** ✅（§陷阱 42）。

## 四、遗留

**无。** 本轮工作已全部入库（`0773e40`，`merge-base --is-ancestor` = **IN remote** ✅），
工作树干净、无未跟踪文件。
