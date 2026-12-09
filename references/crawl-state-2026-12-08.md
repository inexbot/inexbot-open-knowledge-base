# 爬取快照 — 2026-12-08

## 一、总览

| 项目 | 值 |
|---|---|
| 轮次日期 | 2026-12-08 |
| 爬取耗时 | **4m53.6s**（11:01:01 → 11:05:54） |
| 成功/总数 | **944 / 944**（失败 0） |
| index.json | **3,123,265 bytes**（sha12 `7b1a517c2965`） |
| docs 数 | **944**（与 12-07 **逐字节相同**） |
| locale 分布 | zh=**588** / en=178 / kr=178 |
| 网络抓取次数 | **0**（`raw/` 最新 mtime 仍是 **11-27 11:08**） |
| 上游变动 | **无** —— 纯缓存命中，稳态 |
| 姊妹 KB | **565** |

**判定：IDENTICAL（连续第 12 次逐字节持平）**

`raw/` 目录最新 mtime 仍是 2026-11-27 11:08（上游重构 `05.JSON-协议` 目录那次的抓取时间），
本轮 **0 次网络抓取** ⇒ 上游零变更，944 稳态。
耗时 4m54 vs 上轮 4m58（-1.4%）⇒ 全部走缓存，无异常。

> ⚠️ **本轮姊妹 KB 同窗口并发**：姊妹 `inexbot-knowledge-base` 的 crawler 于 11:01:14 启动，
> 本库 crawler 11:01:01 启动 ⇒ 两库在同窗口并发跑（§「姊妹 KB cron 与本 skill 同窗口并发」）。
> 耗时 4m54 仍 `< 5min` ⇒ 落在「常态并发 5-10% 影响」范围内（实测 -1.4% vs 上轮），
> **再次验证「不需要为并发错开 cron 调度」**。

## 二、标准验证序列结果（全绿）

| # | 检查 | 结果 |
|---|---|---|
| 0 | `git status -sb` / `git log` / `git ls-files --others` | ⚠️ 发现 **4 处未入库**（**见 §三**） |
| 0b | `check_crawl_state.py` | ✅ IDENTICAL，944 / 3,123,265 bytes |
| 1 | `check_index_hygiene.py` | ✅ 零宽 0 / 空标题 0 / 幻影 token 可达 0 / 旧 API 可达 0；空 snippet 34（上游空目录页） |
| 2 | `check_retrieval_chain.py` | ✅ **静默降级 ==800 = 0**；短正文 4 条（伺服报警占位页 61–71 B，上游本来就短） |
| 3 | `check_proxy_health.py` | ✅ open **944**（floor 944）/ 姊妹 **565**（floor 562），均 loaded=True |
| 4 | `check_proxy_env.py --units` | ✅ 5 变量 × 三处（线上 environ / `/etc` unit / repo 模板）sha12 全一致 |
| 5 | `check_proxy_staleness.py` | ✅ 线上 PID **2164824** == HEAD `b9def11` → NOT stale，**无需 restart** |
| 6 | `check_reload_timer.py` | ✅ 重载链存活（tid=2216218）；**内存 944 == 磁盘 944** → 已同步；下次 **11:22:05** |
| 7 | `check_md_reachability.py` | ✅ open **944/944**、姊妹 **565/565** 全部可达 |
| 8 | `check_url_to_index_key.py` | ✅ **94/94** 命中；无 800 字静默降级 |
| 9 | `check_citation_links.py` | ✅ **60/60** 实网可达，404 = 0 |
| 10 | `check_token_consistency.py` | ✅ PASS —— 两个 KB token 级不一致 **0** |
| 11 | `check_url_forms.py --kb inexbot-open` | ✅ **DUAL**（两套并存）⇒ 不改代码，保留 `url_suffix` 兼容层 |
| 12 | `check_shared_pitfalls_structure.py` | ✅ 两库各 56 sections / 134 sub-headings，结构完好 |
| 13 | `test_proxy_health_regression.py` | ✅ PASS（floor/target 逻辑回归） |
| 14 | `test_shared_pitfalls_structure.py` | ✅ PASS（完好样本 exit 0 + 损坏样本 exit 1，双方向） |
| 15 | `test_heading_dups_regression.py` | ✅ PASS（4 方向：完好 0 / 注入重复 1 / 新增标题 0 / 围栏 `#` 0） |
| 16 | `check_heading_dups.py --repo .` | ✅ SKILL.md 与 cron-completion-discipline.md 均 **无重复 heading**（new: 0） |
| 17 | `diff_shared_pitfalls.py` | ✅ **IDENTICAL**（sha1 归一 `475f02b9d1ad`）⇒ 本轮无需 cp |
| 18 | journal（按 PID 2164824 切片） | ✅ `Unknown key`=0 / HTTP 500=0 / HTTP 502=0；HTTP 200=**164**（含姊妹库探针） |
| 19 | e2e `check_e2e_request.py` | ✅ **12/12 全 200**，耗时 62.1–239.8s（见 §五） |

## 三、🔴 §陷阱 44 第十七次复现 —— 4 处未入库（含 1 个未跟踪文件）

**轮次第 0 步无条件执行的三条核验**（不看上一轮 `Last run` 是 `ok` 还是 `error:`）：

```bash
git status -sb
git log --oneline -3
git ls-files --others --exclude-standard
```

实测输出：

```
## main...origin/main
 M SKILL.md
 M references/diff-integrity-checks.md
 M references/trap44-round-by-round.md
?? references/git-push-transport-recovery.md      ← 未跟踪！
```

- 上一轮（12-07）`Last run` = **`ok`**（根本没被打断），其报告 §四 明确写着
  「本轮新增物**尚未入库**（工具调用额度耗尽）」⇒ 本轮**按其待办清单补做**，而不是重写。
- ⚠️ **再次出现「未跟踪文件」这一类**：`references/git-push-transport-recovery.md`
  是 12-07 报告里点名的**本轮新增物**，但 12-07 从未 `git add` 它
  ⇒ 若 12-07 用的是 `git add -u` / `git commit -a`，**必然漏掉**（这两个只处理**已跟踪**文件）。
  ⇒ **这是 §陷阱 44 的结构性根因第十七次复现** ⇒ 收尾一律用 `git add -A`。
- **逐条读 diff 确认 4 处内容全部有效**（是 12-07 的真实产出，非姊妹 agent 孤儿产物）：
  - `SKILL.md`：12-07 快照要点 ④（push HTTP/1.1 新变体）+ §陷阱 41 瘦身压点优先级
  - `references/diff-integrity-checks.md`：+81 行，压缩后三项核验方法论
  - `references/trap44-round-by-round.md`：+30 行，12-07 现场（4 处，含 1 个未跟踪）
  - `references/git-push-transport-recovery.md`：**新增** 98 行，push/fetch 同时坏的判读表
- ⇒ **不重写**（§陷阱 14）⇒ `git add -A` → commit `a0f2bd5` → push → §0.9 复核
  **HEAD == REMOTE == `a0f2bd5871f302d18de4c7593b1948f8333e1922`** ✅

### ⭐ 本轮的 push 变体：HTTPS 一次成功

12-07 记录的「push 输出全空 + fetch 报 framing error ⇒ 强制 HTTP/1.1」那条路径，
**本轮首次尝试即成功**（`ab74bd9..a0f2bd5  main -> main`，exit 0 + 正常输出）：

```bash
GIT_HTTP_LOW_SPEED_LIMIT=1 GIT_HTTP_LOW_SPEED_TIME=999 \
  timeout 150 git -c http.version=HTTP/1.1 push origin main
```

⇒ **「push 静默失败」不是常态**，是间歇性通道抖动。
**处置顺序不变**：先 HTTP/1.1 重试 → 失败再切 SSH（`references/git-push-transport-recovery.md`）。

## 四、⭐ 本轮 SKILL.md 字符预算治理（第二次增量瘦身）

本轮开局实测 **99,158 字符**（余量仅 **842**）⇒ 本轮快照 + 指针块需要约 2,000 字符
⇒ **必须先瘦身，否则会撞 §陷阱 41/53 的 100,000 硬上限**（`skill_manage patch` 直接被拒）。

### 压点选择（按 §陷阱 41 的「瘦身的压点优先级」）

| 压点 | 收益 | 风险 | 处置 |
|---|---|---|---|
| ① **「会话细节」散文**（带日期的现场记录） | 大 | 低 | ✅ 已压 |
| ② **「最新一轮」快照块** | 中 | 低 | ✅ 已压（改为指针 + 上一轮要点） |
| ③ **单行超长索引行**（>1,500 字符） | 中 | **中** | ⛔ 未压（本轮无超长行） |

### 本轮实际压掉的 4 处（全部**零信息损失**）

1. **Hermes 工具坑**（`terminal(wait)` / `process(poll)` 60s clamp）——
   3 行日期前缀现场记录 → 1 行「多轮复现」判据。**判据不变**（clamp 到 60s、poll 不尊重 timeout）。
2. **crawler 判活 / 等候的 4 段现场记录**（2026-10-01 inline 方案、2026-10-22 `process(log)` 空输出、
   2026-10-22 sibling warning、2026-10-10 `%CPU` 不可靠）——
   日期前缀 → 「新坑 / 小坑 / 关键坑」分类标签，**判据与对策一字未减**。
   ⚠️ 已核实这些现场记录在 `references/` 里都有对应快照（`crawl-state-2026-10-10.md` /
   `2026-10-22.md` / `shared-proxy-service-pitfalls.md`）⇒ 删的是**冗余**，不是**唯一副本**。
3. **姊妹 KB 并发段**（2026-09-29 1.78x + 2026-10-10 5-10% 两段现场）→ 只留「结论」四条。
4. **restart 启动窗口段**（08-25 / 08-28 / 10-01 三段现场）→ 合并成一段，保留全部数字与结论。

### ⚠️ 顺带修正的**过期数值**（压点时顺带核对「当前值」）

| 位置 | 过期值 | 修正为 | 依据 |
|---|---|---|---|
| `check_proxy_health.py` 说明段 | floor = **832** | floor = **944** | 脚本 `BASELINES["inexbot-open"] = 944`（11-29 已 raise） |
| 健康检查「内存/磁盘时差」段 | 「本轮：磁盘 944 / 内存 832，下次自动重载 13:06:34」 | 改为**不写死具体数字**的表述 | 每轮都过期 ⇒ 属「会话细节」，不该写进 SKILL.md |
| 引用链接示例段 | crawler 报「832/832 成功」 | 「**944/944** 成功」 | 当前 docs 数 |

⇒ 这正是 §陷阱 41 压点优先级里那句「**压完要回头核对所有「当前值」是否仍准确**」的价值：
**12-07 漏成了过期值，12-08 补上了。**

### 压缩后核验

- `check_heading_dups.py --repo .` → SKILL.md / cron-completion-discipline.md 均 **new: 0**（无重复 section）
- 代码围栏配平：168 个 ``` （偶数 ✅）
- 被引用的 reference 均在 `references/` 里存在（`git-push-transport-recovery.md` 本轮新建 ✅）
- ⇒ **不必重跑全套守卫**（只有 `check_heading_dups.py` 读 SKILL.md，其余只读 index.json）

## 五、端到端请求探针（12/12 全 200）

- 日志：`/tmp/e2e-open-20261208.log`（**带库名后缀**，避免与姊妹 KB 的 `/tmp/e2e-2026-12-08.log` 互相覆盖）
- 结果：**12/12 全 200**，0 次 502，耗时区间 **62.1–239.8s**
- 姊妹 KB 探针**同窗口并行**、日志独立 ⇒ 未互相污染；姊妹本轮同样 **12/12 全 200** ✅

| # | 查询 | HTTP | 耗时 |
|---|---|---|---|
| 1 | `C1102 控制器 通讯接口 有哪些` | 200 | 131.4s |
| 2 | `C1102 控制器 通讯接口 有哪些` | 200 | 125.9s |
| 3 | `C1102 控制器 通讯接口 有哪些` | 200 | 70.9s |
| 4 | `C1102 控制器 通讯接口 有哪些` | 200 | 101.0s |
| 5 | `冲压工艺 手册 参数设置` | 200 | 67.6s |
| 6 | `冲压工艺 手册 参数设置` | 200 | 86.8s |
| 7 | `冲压工艺 手册 参数设置` | 200 | 62.1s |
| 8 | `冲压工艺 手册 参数设置` | 200 | 92.2s |
| 9 | `示教器 操作手册 功能说明` | 200 | **239.8s**（长尾） |
| 10 | `示教器 操作手册 功能说明` | 200 | 102.9s |
| 11 | `示教器 操作手册 功能说明` | 200 | 100.8s |
| 12 | `示教器 操作手册 功能说明` | 200 | 101.5s |

> ⭐ **长尾观察**：第 9 次 **239.8s** 明显高于同查询其余 3 次（100–103s），
> 但**远低于 proxy 上游 timeout（1800s）** ⇒ 不是 timeout 类故障，未触发 502。
> 这正是 §陷阱 22 的意义：**客户端 timeout 必须 > proxy 上游 timeout**，
> 否则这种长尾会被客户端先掐断成假 `000`（exit 28）。
> ⇒ **长尾 ≠ 故障**；判据是「有没有 502 / 500」，不是「单次耗时长」。
>
> 📌 姊妹 KB 本轮探针耗时 **93.4–218.0s**，同样 **12/12 全 200** ⇒
> 两库并行压 gateway 时仍无 timeout 故障。

## 六、本轮遗留

1. **§陷阱 44 补做已完成**（4 处 → commit `a0f2bd5` → push → 远端复核 ✅）。
2. **本轮文档已 commit** `9ed55b3`（12-08 快照 + SKILL.md 瘦身 + 过期数值修正）→ push ✅ →
   远端复核 `HEAD == REMOTE == 9ed55b348817d91041b5108f6eba53ea202fdb67` ✅
   （HTTPS fetch 一次 129s 超时 ⇒ 按 `references/git-push-transport-recovery.md`
   切 SSH 复核 ⇒ **IN remote: YES**）。
3. **SKILL.md 字符预算**：本轮压缩后余量见 §七；**下轮开局仍需先量一次**（这是每轮必做的动作）。
4. **无待部署补丁** —— 本轮**没有**改 proxy 代码、**没有**改 unit ⇒ **不需要 restart**
   （`check_proxy_staleness.py` = NOT stale，`check_reload_timer.py` = 内存 == 磁盘）。
5. **无遗留压测进程**，端口仅 8643（proxy）+ 8642（gateway）；两库 e2e 探针均已退出。

## 七、体积与提交

| 项 | 值 |
|---|---|
| SKILL.md（压缩前） | 99,158 字符（余量 842） |
| SKILL.md（压缩后） | **98,090 字符**（余量 **1,910**） |
| 本轮 commit | `a0f2bd5`（12-07 补做）→ `9ed55b3`（本轮文档 + 瘦身） |
| 远端复核 | `merge-base --is-ancestor` = **IN remote: YES**（HTTPS + SSH 两条通道均确认） |
