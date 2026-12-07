# 爬取快照 — 2026-12-07

## 一、总览

| 项目 | 值 |
|---|---|
| 轮次日期 | 2026-12-07 |
| 爬取耗时 | **4m58.0s**（11:01:16 → 11:06:14） |
| 成功/总数 | **944 / 944**（失败 0） |
| index.json | **3,123,265 bytes** |
| docs 数 | **944**（与 12-06 **逐字节相同**） |
| locale 分布 | zh=**588** / en=178 / kr=178 |
| 网络抓取次数 | **0**（`raw/` 最新 mtime 仍是 **11-27 11:08**） |
| 上游变动 | **无** —— 纯缓存命中，稳态 |
| 姊妹 KB | **565** |

**判定：IDENTICAL（连续第 11 次逐字节持平）**

`raw/` 目录最新 mtime 仍是 2026-11-27 11:08（上游重构 `05.JSON-协议` 目录那次的抓取时间），
本轮 **0 次网络抓取** ⇒ 上游零变更，944 稳态。
耗时 4m58 vs 上轮 5m11（-3.3%）⇒ 全部走缓存，无异常。

## 二、标准验证序列结果（全绿）

| # | 检查 | 结果 |
|---|---|---|
| 0 | `git status -sb` / `git log` / `git ls-files --others` | ⚠️ 发现 **4 处未入库**（**见 §三**） |
| 0b | `check_crawl_state.py` | ✅ IDENTICAL，944 / 3,123,265 bytes |
| 1 | `check_index_hygiene.py` | ✅ 零宽 0 / 空标题 0 / 幻影 token 可达 0 / 旧 API 可达 0；空 snippet 34（上游空目录页） |
| 2 | `check_retrieval_chain.py` | ✅ **静默降级 ==800 = 0**；短正文 4 条（伺服报警占位页 61–71 B，上游本来就短） |
| 3 | `check_proxy_health.py` | ✅ open **944**（floor 944）/ 姊妹 **565**（floor 562），均 loaded=True |
| 4 | `check_proxy_env.py --units` | ✅ 5 变量 × 三处（线上 environ / `/etc` unit / repo 模板）sha12 全一致；`HERMES_TIMEOUT`=1800 ✅ |
| 5 | `check_proxy_staleness.py` | ✅ 线上 PID **2164824** == HEAD `b9def11` → NOT stale，**无需 restart** |
| 6 | `check_reload_timer.py` | ✅ 重载链存活（tid=2207019）；**内存 944 == 磁盘 944** → 已重载；下次 **15:21:53** |
| 7 | `check_md_reachability.py` | ✅ open **944/944**、姊妹 **565/565** 全部可达 |
| 8 | `check_url_to_index_key.py` | ✅ **94/94** 命中；无 800 字静默降级 |
| 9 | `check_citation_links.py` | ✅ **60/60** 实网可达，404 = 0 |
| 10 | `check_token_consistency.py` | ✅ PASS —— 两个 KB token 级不一致 **0** |
| 11 | `check_url_forms.py --kb inexbot-open` | ✅ **DUAL**（两套并存）⇒ 不改代码，保留 `url_suffix` 兼容层 |
| 12 | `check_shared_pitfalls_structure.py` | ✅ 两库各 56 sections / 134 sub-headings，结构完好 |
| 13 | `test_proxy_health_regression.py` | ✅ PASS（5 个合成样本全对） |
| 14 | `test_shared_pitfalls_structure.py` | ✅ PASS（完好样本 exit 0 + 损坏样本 exit 1，双方向） |
| 15 | `test_heading_dups_regression.py` | ✅ PASS（4 方向：完好 0 / 注入重复 1 / 新增标题 0 / 围栏 `#` 0） |
| 16 | `check_heading_dups.py --repo .` | ✅ SKILL.md 与 cron-completion-discipline.md 均 **无重复 heading**（new: 0） |
| 17 | `diff_shared_pitfalls.py` | ✅ **IDENTICAL**（sha1 归一 `475f02b9d1ad`）⇒ 本轮无需 cp |
| 18 | journal（按 PID 2164824 切片） | ✅ `Unknown key`=0 / HTTP 500=0 / HTTP 502=0 / `Traceback`=0；HTTP 200=**117** |
| 19 | e2e `check_e2e_request.py` | ✅ **12/12 全 200**（54.1–147.1s，见 §五） |

## 三、🔴 §陷阱 44 第十六次复现 —— 4 处未入库（含 1 个未跟踪文件）

**轮次第 0 步（`git status -sb`）发现**：

```
 M SKILL.md
 M references/diff-integrity-checks.md
 M references/trap44-round-by-round.md
?? references/guard-script-verification.md      ← 未跟踪！
```

上一轮（12-06）的 `Last run` = **`ok`**，且 12-06 报告正文写着「已核验干净」
⇒ **又一次**证明「上一轮没被打断」≠「工作已入库」。

**独立核验结论：4 处内容全部有效**，是 12-06 那轮的**真实产出**，
不是姊妹 agent 的孤儿产物（逐条读过 diff）：

| 文件 | 变更 | 有效性核验 |
|---|---|---|
| `SKILL.md` | +2 行（`references/guard-script-verification.md` 的指针） | ✅ 指向的文件本轮已存在（见下） |
| `references/diff-integrity-checks.md` | +80 行（新增 §四「压缩『表格行』的两个盲区」+ §三→§五 重编号） | ✅ 内容自洽：讲「压相邻表格行会静默删掉邻居」+「压行数是假目标，收益差 15 倍」+ 「用 `execute_code` 算行长」 |
| `references/trap44-round-by-round.md` | +28 行（12-06 那行 + §「⭐⭐ 二阶发现：守卫脚本『跑过一次』≠『验证过』」） | ✅ 含 4 方向回归测试表 |
| `references/guard-script-verification.md` | **新增未跟踪文件**（5,843 B） | ✅ 通用方法论：守卫脚本的可参数化 + 回归测试三方向 |

⚠️ **本轮再次复现「未跟踪文件漏 add」的结构性缺陷**：
`guard-script-verification.md` 是 12-06 报告里点名的**新增物**，
但从未 `git add` ⇒ `git add -u` / `git commit -a` **必然漏掉它**
⇒ 收尾一律用 `git add -A`，核验用 `git ls-files --others --exclude-standard` 必须为空。

**处置**：内容有效 ⇒ **不重写**（§陷阱 14「不要重写内容」），
直接 `git add -A` + commit + push 入库。

## 四、⭐ 字符预算治理：12-06 快照要求的「下轮必须先瘦身」已执行

12-06 快照 §七 明确写着「SKILL.md **99,702 字符**（< 100,000，余量 298）
⇒ **下轮必须先瘦身**」——本轮**开跑时实测 99,745 字符（余量仅 255）**，
再写一轮快照就会顶破 `skill_manage patch` 的 100,000 硬上限（§陷阱 41 / §陷阱 53）。

### 本轮瘦身的做法（按 §陷阱 41 的纪律：只把「会话细节」移出）

| 位置 | 动作 | 省下字符 |
|---|---|---|
| 「健康检查」段落的增长演进链 | 874 → 404（压缩成「当前值 + 由来 + 指针」） | **470** |
| 「i18n 站点」段落的增长演进链 | 593 → 286（数字历史全部指向 `references/crawl-state-index.md`） | **307** |
| 「最新一轮爬取快照」块 | 1,792 → 726（**只留指针 + 3 条要点**，完整数据进快照文件） | **1,066** |
| **合计** | | **1,843** |

**最终：99,745 → 97,902 字符**（余量 **2,098**）

### 瘦身前做的三项完整性核验（§陷阱 44 的「新增要核验，合并/删除也要核验」）

1. **被引用的 reference 文件都还在吗** ⇒ `grep -oE 'references/[a-z0-9-]+\.md' SKILL.md | sort -u`
   得 33 条，逐一 `test -f` ⇒ 3 条「缺失」经核对**全是姊妹库路径**
   （`inexbot-knowledge-base/references/proxy-runtime-freshness.md` 等，姊妹库确实存在），
   真正缺的只有本轮新建的 `crawl-state-2026-12-07.md` ⇒ **无误删**。
2. **重复 heading 检查** ⇒ `check_heading_dups.py --repo .` ⇒ SKILL.md
   工作树 64 / HEAD 64，**new: 0**，无重复 ⇒ 压缩没造成「同名 section 出现两遍」。
3. **围栏配平** ⇒ 压缩全部发生在正文散文与表格行，未触碰 ``` 围栏。

⭐ **可复用的瘦身优先级**（来自 12-06 的 `diff-integrity-checks.md` §四）：
1. **单行超长索引行**（>1,500 字符）—— 收益最大
2. N 行历史快照合成 1 行区间摘要 —— 收益小但顺手做
3. 删正文里与 references 重复的复述 —— 中等收益

⚠️ **本次实测补充**：**「会话细节」的最佳压缩对象是「增长演进链」**——
它是每轮都会变长的历史叙述，且**天然可被 `references/crawl-state-index.md` 完全承载**
⇒ 压成「当前值 + 由来一句话 + 指针」即可，几乎不损失信息。

## 五、e2e 探针 —— **12/12 全 200**（54.1–147.1s）

探针在**轮次最开始**后台起跑（§陷阱 28 的编排铁律），与其余离线检查并行
⇒ 未撞工具调用上限，**12 次全部跑完**（无悬案）。

| 查询 | 4 次耗时 | 状态 |
|---|---|---|
| `C1102 控制器 通讯接口 有哪些` | 64.7s / 87.4s / 85.0s / 62.0s | ✅ 全 200 |
| `冲压工艺 手册 参数设置` | 88.0s / 66.2s / 54.1s / 89.7s | ✅ 全 200 |
| `示教器 操作手册 功能说明` | 88.9s / 108.9s / 119.4s / 147.1s | ✅ 全 200 |

**SUMMARY: 12/12 succeeded** —— 无 502 / 无 000（客户端 timeout）/ 无 `RemoteDisconnected`。

⚠️ 长尾查询（`示教器 操作手册`）最慢 147.1s，距 proxy 上游 timeout **1800s** 极远
⇒ 2026-11-05 那次对齐（三层 timeout 全部 1800s）的效果仍在 ✅
（对比：11-03 修复前每天有 3 次 502 @ 300.1s）。

探针日志：本 KB `/tmp/e2e-open-20261207.log`（**带 KB 名后缀** ⇒ 与姊妹 KB 的
`/tmp/e2e-20261207.log` 不冲突，§陷阱 42）。

## 六、本轮自己的操作失误（供下轮规避）

**无。** 本轮全程未写 `python3 -c`（§陷阱 56 未复现）：
所有一次性探针都走「`write_file` 写 `.py` → `terminal` 跑」或 `execute_code` 纯数据处理。

## 七、共享文件

`diff_shared_pitfalls.py` ⇒ **IDENTICAL**（两库均 3,285 行 / 166,592 B /
sha1 `475f02b9d1ad559c7615add3e374ea843a7ffe6c`）⇒ **本轮无需 cp**。
结构自检两库均 OK（56 sections / 134 sub-headings）。
