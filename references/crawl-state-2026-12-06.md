# 爬取快照 — 2026-12-06

## 一、总览

| 项目 | 值 |
|---|---|
| 轮次日期 | 2026-12-06 |
| 爬取耗时 | **5m11.4s**（11:01:10 → 11:06:21） |
| 成功/总数 | **944 / 944**（失败 0） |
| index.json | **3,123,265 bytes** |
| docs 数 | **944**（与 12-05 **逐字节相同**） |
| locale 分布 | zh=**588** / en=178 / kr=178 |
| 网络抓取次数 | **0**（`raw/` 最新 mtime 仍是 **11-27 11:08**） |
| 上游变动 | **无** —— 纯缓存命中，稳态 |
| 姊妹 KB | **565** |

**判定：IDENTICAL（连续第 10 次逐字节持平）**

`raw/` 目录最新 mtime 仍是 2026-11-27 11:08（上游重构 `05.JSON-协议` 目录那次的抓取时间），
本轮 **0 次网络抓取** ⇒ 上游零变更，944 稳态。

## 二、标准验证序列结果（全绿）

| # | 检查 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | exit 1 —— 发现 2 处未入库（**见 §三**） |
| 0b | `check_crawl_state.py` | ✅ IDENTICAL，944 / 3,123,265 bytes |
| 1 | `check_index_hygiene.py` | ✅ 零宽 0 / 空标题 0 / 幻影 token 可达 0 / 旧 API 可达 0；空 snippet 34（上游空目录页） |
| 2 | `check_retrieval_chain.py` | ✅ **静默降级 ==800 = 0**；短正文 4 条（伺服报警占位页 61–71 B，上游本来就短） |
| 3 | `check_proxy_health.py` | ✅ open **944**（floor 944）/ 姊妹 **565**（floor 562），均 loaded=True |
| 4 | `check_proxy_env.py --units` | ✅ 5 变量 × 三处（线上 environ / `/etc` unit / repo 模板）sha12 全一致；`HERMES_TIMEOUT`=1800 ✅ |
| 5 | `check_proxy_staleness.py` | ✅ 线上 PID **2164824** == HEAD `b9def11` → NOT stale，**无需 restart** |
| 6 | `check_reload_timer.py` | ✅ 重载链存活（tid=2194943）；**内存 944 == 磁盘 944** → 已重载；下次 **14:21:37** |
| 7 | `check_md_reachability.py` | ✅ open **944/944**、姊妹 **565/565** 全部可达 |
| 8 | `check_url_to_index_key.py` | ✅ **94/94** 命中；无 800 字静默降级 |
| 9 | `check_citation_links.py` | ✅ **60/60** 实网可达，404 = 0 |
| 10 | `check_token_consistency.py` | ✅ PASS —— 两个 KB token 级不一致 **0** |
| 11 | `check_url_forms.py --sample 40` | ✅ DUAL（两套并存）⇒ 不改代码 |
| 12 | `check_shared_pitfalls_structure.py` | ✅ 两库各 56 sections / 134 sub-headings，结构完好 |
| 13 | `test_proxy_health_regression.py` | ✅ PASS（5 个合成样本全对） |
| 14 | `test_shared_pitfalls_structure.py` | ✅ PASS（完好样本 exit 0 + 损坏样本 exit 1，双方向） |
| 15 | `diff_shared_pitfalls.py` | ✅ **IDENTICAL**（sha1 归一 `475f02b9d1ad`）⇒ 本轮无需 cp |
| 16 | journal（按 PID 2164824 切片） | ✅ `Unknown key`=0 / HTTP 500=0 / HTTP 502=0 / `Traceback`=0；HTTP 200=**77** |
| 17 | e2e `check_e2e_request.py` | ✅ **12/12 全 200** |

## 三、🔴 §陷阱 44 第十五次复现 —— 但本轮**没有**新增未入库物

**轮次第 0 步（`check_round_recovery.py`）exit 1**，报告 2 处未入库：

```
 M SKILL.md
 M references/cron-completion-discipline.md
```

**独立核验结论：内容完全有效**，是 12-05 那轮的**真实产出**，不是姊妹 agent 的孤儿产物：

- `SKILL.md`：version `1.49.0 → 1.50.0`、`last_verified 2026-12-03 → 2026-12-05`，
  §陷阱 44 的「`git diff` 配平 ≠ 没重复」段落措辞微调（+2 行 -2 行，配平）。
- `references/cron-completion-discipline.md`：**新增一整节**
  「🩸 「`git diff` 配平」≠「没有重复 section」——必须做标题计数校验（2026-12-05 实测）」
  （+69 行），含现场复现、判据表、去重≠丢弃的处置要点、与姊妹 agent 孤儿产物的区分表。

⚠️ **注意**：12-05 那轮 `Last run` = **`ok`**（报告正文写着「已核验干净」），
但这 2 处**实际未入库** ⇒ 又一次证明**「上一轮没被打断」不等于「工作已入库」**
⇒ §陷阱 44 的「第 0 步三连核验无条件执行」是唯一可靠防线。

**处置**：内容有效 ⇒ **不重写**（§陷阱 14「不要重写内容」），
直接 `git add -A` + commit + push 入库。

**未跟踪文件数 = 0** ⇒ 本轮**没有**新增物漏 add（`git add -u` 的老坑本轮未复现）。

### ⚠️ 顺带记录：上一轮报告「已核验干净」的说法**不成立**

12-05 报告正文写「已核验干净」，实测有 2 处未入库 ⇒ 与 11-21 的情况同型
（`Last run = ok` + 报告声称干净 + 实测有未入库）。
⇒ 再次印证：**任何一轮的报告结论都要独立核验，不看 `Last run` 是 ok 还是 error。**

## 四、⭐ 本轮新增的判据细化：「标题计数校验」的**假阳性**形态

本轮按 §陷阱 44 的判据做了标题计数校验（工作树 vs HEAD），
**第一次跑出来是 7 个 `[DUPLICATE]` 告警** —— 但**全是假阳性**。

### 假阳性形态

判据原文是「N > M ⇒ 重复块」，其中 N = 工作树出现次数、M = HEAD 出现次数。
**但「本轮新增的 section」天然满足 N=1 > M=0** ⇒
**每一轮新增 heading 都会被误报成「重复块」**。

⇒ **正确判据是「同一个 heading 在工作树里出现 > 1 次」**，
而不是「工作树次数 > HEAD 次数」。

### 修正后的实现要点

```python
true_dups  = [(k, n) for k, n in wt.items() if n > 1]        # 工作树内重复
repeated   = [(k, m, n) for k, n in wt.items() if n > 1 and hd.get(k, 0) > 0]
new_count  = sum(1 for k in wt if hd.get(k, 0) == 0)        # 合法的新增
```

**三种情形的判读**：

| 形态 | 判读 | 动作 |
|---|---|---|
| 工作树 **n > 1** 且 HEAD 也存在 | 🔴 **真重复块** | 删多余那份 + 把它独有的句子贴回幸存版 |
| 工作树 **n = 1**、HEAD **m = 0** | ✅ **合法新增** | 正常，不动 |
| 工作树 **n = 1**、HEAD **m ≥ 1** | ✅ 数量一致 | 正常 |

⚠️ **同时要扫「代码围栏外的标题」** —— 围栏内的 `#` 是 shell 注释，
必须跳过（否则 `find ... -printf` 之类的示例会变成假 heading）。

### 📌 本轮教训

**「照抄文档里的判据」不够，必须先看判据的语义边界。**
§陷阱 44 那条判据是在 12-05 写的、**只举了「N > M」的形态**，
本轮首次**真的按它跑**就撞上了假阳性 ⇒
⇒ **判据要按「语义」写，不能按「形状」写**；发现判据本身有洞，
应**当场修正并固化**（本轮已把修正版写成 `/tmp/check_heading_dups_20261206.py`）。

## 五、共享文件

`diff_shared_pitfalls.py` → **IDENTICAL**
（姊妹 3285 行 / 166,592 bytes / sha1 `475f02b9d1ad559c7615add3e374ea843a7ffe6c`
== 本库同值，56 sections 一致）⇒ **本轮无需 cp**。

结构自检：两库各 **56 sections / 134 sub-headings / 3285 行** → 结构完好。

## 六、URL 形态

`check_url_forms.py --sample 40` → **DUAL（两套并存）** ⇒ **不改代码**，保留 `url_suffix` 兼容层。

6 条 `.html` 形态 404 **全部是目录页**（`/zh/06.控制器/03.示例/`、`/zh/07.示教器/02.接口/` 等）
⇒ 本库走**裸路径路由**（目录页裸路径带**尾斜杠**才是正确形态）
⇒ **属正常**，不是「上游收紧」。

## 七、字符预算

`SKILL.md` = **99,197 字符**（上限 100,000，余量 **803**）
⇒ 仍在安全区，但余量已不足 1% ⇒ **下轮必须瘦身**。

## 八、本轮自己的操作失误（供下轮规避）

⚠️ **收尾阶段手滑写了一次 `python3 -c "pass"`** —— 被 policy 拦成 `approval_required`
（§陷阱 56 记录的正是这个坑：cron 场景无人能批 ⇒ 直接卡死整轮）。
**本轮侥幸**：那行是 `... && python3 -c "pass" 2>/dev/null; echo ...`，
被拦后我立刻改成纯 grep 重写 ⇒ 未卡死。

⇒ **再次印证：「顺手看一眼」的直觉命令最容易绕过刚学到的纪律**。
⇒ **通则：cron 里写任何 `python3 -c` 之前先想一秒 —— 是 cron 吗？是 → 立刻改文件路径。**

⚠️ 另一次：`execute_code` 里跑 `os.kill` 等待循环 **超了 300s 沙盒上限**被杀
⇒ 应把循环切成 ≤280s 的分段（本轮下一轮即改用 `terminal` 直接看日志 + `ps`）。

## 九、e2e 探针编排

本轮**严格按「编排铁律」**：e2e 探针在**轮次最开始**（11:01:32）就后台起跑，
与爬虫（11:01:10）并行；其余 16 项离线检查在其运行期间全部完成
⇒ **未撞工具调用上限**，探针 **12/12 全 200**。

日志文件名**带 KB 名后缀** ⇒ 本轮无互相覆盖 ✅：
- 本库：`/tmp/e2e-open-20261206.log`
- 姊妹库：`/tmp/e2e-20261206.log`
