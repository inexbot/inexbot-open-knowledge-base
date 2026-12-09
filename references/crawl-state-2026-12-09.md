# 纳博特开放平台知识库爬取报告 — 2026-12-09

## 一、爬虫结果：上游零变化，944 持平（连续第 13 次逐字节一致）

| 项 | 结果 |
|---|---|
| `crawler.py` | **944/944 成功，失败 0**（全缓存命中），耗时 **5m35.0s**（11:00:55 → 11:06:30） |
| `index.json` | 944 条 / **3,123,265 bytes** —— **与 12-08 逐字节相同** |
| locale | zh=**588** / en=178 / kr=178 |
| md / raw | 2077 / 2077；`check_crawl_state.py` 判定 **IDENTICAL** |
| 网络抓取次数 | **0**（日志 `✓`=0；`raw/` 最新 mtime 仍是 **11-27 11:08**）⇒ 上游零变更 |
| 姊妹 KB | **565**（未变） |

姊妹 KB 同窗口并发启动（11:01:14），本库耗时 5m35 仍 `< 6min`（常态区间 5m02–5m31）
⇒ 再次验证「无需为并发错开 cron 调度」。

## 二、验证闭环：全绿

| 检查 | 结果 |
|---|---|
| 端到端 e2e | **12/12 全 200**，0×502（耗时见 §四） |
| journal（按 PID 切片） | `Unknown key`=0 / **HTTP 500=0 / 502=0** / Traceback=0 / HTTP 200=176 |
| 索引卫生 | 零宽 0 / 空标题 0 / 幻影 token 可达 0 / 旧 API 可达 0；空 snippet 34（上游空目录页） |
| 检索链路 | 静默降级(==800)=**0**；短正文 4 条（伺服报警占位页，上游本就 61–71 B） |
| md 可达性 | open **944/944**、姊妹 **565/565** |
| URL→index-key | **94/94** |
| 引用链接 | **60/60 全 200**（cjk 池 586） |
| token 级一致性 | **0 处不一致**（两库） |
| proxy 环境 | 5 变量 × 3 处（进程 / `/etc` unit / repo unit）sha12 **全部一致** |
| proxy 新鲜度 | **NOT stale**（live source == HEAD `b9def11`） |
| 重载链 | 存活，tid=2227210，下次重载 **12:22:21**；**内存 944 == 磁盘 944** |
| URL 形态 | **VERDICT: DUAL** ⇒ 不改代码，保留 `url_suffix` 兼容层 |
| 快照索引覆盖率 | **exit 0**（62/62 全覆盖，**本轮修完两个 bug 后**） |
| 回归测试 | 快照覆盖率 5/5、heading dups 4/4、共享结构 2/2、proxy health 5/5 —— 全绿 |
| 共享 pitfalls | 两库 **IDENTICAL**（sha1 `475f02b9d1ad`，56 sections / 134 sub-headings）⇒ **无需 cp** |

⇒ **全程零 proxy restart**（内容未变 + 代码未改 + 内存已同步）。

## 三、本轮四个真实发现

### ① 🔴 §陷阱 44 第十八次复现 —— 上一轮被 429 打断，5 处未入库

12-08 那轮 `Last run` = **`error: RuntimeError: HTTP 429`**（其报告正文里的提交结论按
§陷阱 14 一律作废）。本轮第 0 步独立核验：

```
 M SKILL.md                              M references/crawl-state-2026-12-08.md
 M references/crawl-state-index.md
?? references/snapshot-index-coverage-guard.md      ← 未跟踪
?? scripts/check_snapshot_index_coverage.py         ← 未跟踪
```

逐条读 diff 确认内容全部有效 ⇒ **不重写** ⇒ `git add -A` 入库
（⚠️ `git add -u` 会漏掉两个 `??` 新增物 —— §陷阱 44 的根因）。

### ② ⭐⭐ 快照覆盖率守卫有**两个真 bug**（恒红守卫 = 比没守卫更糟）

第 0 步跑刚补进来的守卫 ⇒ **exit 1**，报 3 个快照缺索引行，
**但索引表里明明写着其中两个的全名** ⇒ 说明**守卫自己写错了**。
按 §陷阱 47（「恒红」与「恒绿」同样无用）深挖，定位到两个 bug：

| # | bug | 后果 | 修复 |
|---|---|---|---|
| **1** | `SNAP_RE` 只匹配**纯日期** stem ⇒ **带后缀的快照**（`crawl-state-2026-11-06-assets.md` / `crawl-state-2026-11-23-skill-updates.md`）**永远无法被覆盖** | **守卫恒红** ⇒ 被无视 ⇒ 真缺口反而漏过去 | 先按**完整文件名**匹配（`FULL_RE`），再对纯日期快照套区间语义 |
| **2** | glob `crawl-state-*.md` 把**索引表自己**（`crawl-state-index.md`）当成快照 | **恒定多一条假缺口** | 从快照集合排除索引表自己的 stem |

⚠️ **bug 1 在姊妹 KB 不会暴露** —— 实测她的 `references/` 里**没有任何带后缀的快照文件**
⇒ **必须在本库修，不能「等上游修」**（§陷阱 46 的又一次印证）。

### ③ ⭐ 新增 5 样本回归测试 —— **当场抓出我自己写的测试样本有错**

`scripts/test_snapshot_index_coverage.py`（本轮新增，姊妹只有 3 样本）：
case1_good=0 / case2_missing=1 / case3_gap=1 / **case4_suffixed_covered=0** / **case5_suffixed_missing=1**。

⚠️ **首版 case4 失败**（期望 0 实得 1）—— 深查发现**是测试样本写错了**
（case4 的索引表只列了 `12-01`，漏掉 12-02..12-04 ⇒ 守卫**正确地**报了缺失）。
⇒ **教训**：测试失败时先分清「**守卫错了**」还是「**样本错了**」——
当成同一个问题会去改本来正确的代码。
**case5 是刻意加的「防修成恒绿」样本** —— 只跑 case4 分不出假绿。

### ④ ⚠️ SKILL.md 字符预算只剩 **103 字符**（§陷阱 41 / 53 红线）

开局 `len(SKILL.md)` = **99,897** ⇒ 距 100,000 硬上限**仅剩 103 字符**
⇒ 再写一行就要顶破、`skill_manage patch` 会被直接拒。
处置：把 12-07 / 12-08 两轮的**逐轮会话细节**（要点清单、未入库警告）压成
**「可执行判据 + 指针」**（逐轮明细已在 `references/crawl-state-index.md` 与各轮快照里）。
⇒ **99,897 → 99,122 字符（余量 878）**，`check_heading_dups.py` new=0、代码围栏 126 配平。

## 四、e2e 探针（按编排铁律在轮次最开始起跑）

探针于 **11:00:55** 起跑（与 crawler 同时），**12/12 全 200，0×502**：

| 查询 | 次数 | 耗时（秒） |
|---|---|---|
| `C1102 控制器 通讯接口 有哪些` | 4 × 200 | 85.4 / 98.9 / 107.9 / 109.2 |
| `冲压工艺 手册 参数设置` | 4 × 200 | 64.6 / 67.5 / 103.4 / 109.0 |
| `示教器 操作手册 功能说明` | 4 × 200 | 111.3 / 133.4 / 161.5 / 163.0 |

⇒ 全部耗时 **64.6–163.0s**，**远低于** proxy 上游 timeout（1800s）
⇒ 未触发 502；最长一次 163s 属**正常长尾**（判据是「有没有 502/500」，不是「单次耗时长」）。
姊妹 KB 同窗口并行亦 **12/12 全 200**；**两库日志文件名带库名后缀，未互相覆盖**（§陷阱 42）。
探针总耗时约 **19 分钟**（11:00:55 → 约 11:20），全程未撞工具调用上限。

## 五、提交与推送（§0.9 远端复核）

| commit | 内容 |
|---|---|
| `f1881b1` | 12-08 遗留 5 处补做 + 快照覆盖率守卫**两个 bug 修复** + 5 样本回归 + 12-09 快照 |

push 用 `git -c http.version=HTTP/1.1` **一次成功**（`9ed55b3..f1881b1`）；
复核 fetch（同样带 `-c http.version=HTTP/1.1`）成功 ⇒
`HEAD == REMOTE == f1881b1aefda289c8a7a4c76509ba7d1f05f3b07`，**IN remote: YES**。

**逐个核验「报告点名的每个新增物」已在 `git log`**（§陷阱 44 的收尾判据）：

```
OK   references/crawl-state-2026-12-09.md
OK   scripts/check_snapshot_index_coverage.py
OK   scripts/test_snapshot_index_coverage.py
OK   references/snapshot-index-coverage-guard.md
OK   references/crawl-state-index.md
OK   SKILL.md
```

`git status --short` **空**；`git ls-files --others --exclude-standard` **空**（无未跟踪漏 add）。

## 六、遗留（下一轮前置）

1. **SKILL.md 字符预算**：现余量 **878 字符** ⇒ 下轮开局仍须先量一次；
   逼近 900 时按 §陷阱 41 的压点优先级（增长演进链 > 最新一轮块 > 超长索引行）瘦身。
2. **本库的 `check_snapshot_index_coverage.py` 与姊妹库不再相同**（本库修了两个姊妹没有的 bug）
   ⇒ **不要用「两库 sha1 一致」当同步判据**（§陷阱 23 的脚本例外）。
3. **无待部署补丁** —— 本轮未改 proxy 代码/unit ⇒ 不需 restart；无遗留压测进程，端口仅 8643 + 8642。
