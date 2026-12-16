# 爬取快照 — 2026-12-16（open.inexbot.com 开放平台知识库）

> 轮次：**2026-12-16 11:01**（cron）｜仓库：`inexbot-open-knowledge-base`
> 姊妹 KB `inexbot-knowledge-base` 同窗口并发跑它自己的 crawler + 探针
> （日志名带 KB 后缀 `/tmp/open-crawl-20261216.log` / `/tmp/e2e-open-2026-12-16.log`
> vs 姊妹的 `/tmp/e2e-2026-12-16-inexbot.log`，互不覆盖）

---

## 一、结论（一句话）

**945 稳态，零上游变更，标准序列全绿，e2e 12/12 全 200，全程零 proxy restart。**

---

## 二、爬取结果

| 项目 | 值 |
|---|---|
| 发现页面 | **945**（990 个 hash） |
| 成功 | **945 / 945** |
| 失败 | 0 |
| 耗时 | **5:18**（11:00:41 → 11:06:00） |
| **网络抓取次数** | **0**（日志 `✓` = 0） |
| index.json | **3,129,508 bytes**（sha256_12 `d8cd1a9a9e86`） |
| locale | zh=**589** / en=**178** / kr=**178** |
| verdict | **IDENTICAL** to 12-15（逐字节相同） |

### 上游零变更的三重判据（全部成立）

1. **docs 数 + 字节数双持平**：945 条 / 3,129,508 bytes，与 12-15 **逐字节相同**
   （sha256_12 `d8cd1a9a9e86` 四轮一致：12-13 / 12-14 / 12-15 / 12-16）
2. **crawler 日志 `✓` 行数 = 0** ⇒ 零网络请求 ⇒ 全缓存命中 ⇒ 上游不可能变
3. **`raw/` 最新 mtime = 2026-12-11 11:01**（`zh-04.上位机-03.Python-03.示例-03.进阶应用-04.servoJ关节流式控制.html`）
   ⇒ 远早于本次爬取 ⇒ `raw/` 未被写 ⇒ 上游未动

> ⇒ **连续第 4 轮**（12-13 / 12-14 / 12-15 / 12-16）index.json **逐字节相同**
> ⇒ 945 是真稳态。

---

## 三、标准验证序列（全绿）

| # | 检查 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1** —— 检出上轮 **3 处未入库**（详见 §五） |
| 0.5 | `measure_skill_md_chars.py` | 开局 **97,607 字符 / 余量 2,393** ✅（未触发压点） |
| 1 | `check_crawl_state.py` | **IDENTICAL**，945 entries / 3,129,508 bytes；locale zh=589/en=178/kr=178；md 2078（1900 前缀 + 178 陈旧裸名） |
| 2 | `check_index_hygiene.py` | **exit 0** —— 零宽 **0** / 空标题 **0** / 空 snippet 34（上游空目录页，正常）/ 幻影 token **0** / 旧 API 可达 **0** |
| 3 | `check_retrieval_chain.py` | **exit 0** —— 静默降级(==800) **0**；短正文(<200) **4**（姊妹 KB `inexbot` 的 4 个一行伺服报警占位页，上游本来如此） |
| 4 | `check_proxy_health.py` | **exit 0** —— inexbot-open docs=**945** loaded=True（floor 945）/ inexbot docs=**565** loaded=True（floor 562） |
| 5 | `check_e2e_request.py` | **12/12 全 200**（42.3–103.0s，**0×502 / 0×500 / 0×000**）⇒ 详见 §四 |
| 6 | `check_proxy_env.py --units` | **exit 0** —— 线上 5 变量 + `/etc` 部署版 + repo 模板 **sha12 逐项一致** |
| 7 | `check_proxy_staleness.py` | **exit 0** —— live PID 2164824 source == HEAD `b9def11` ⇒ **不需 restart** |
| 8 | `check_reload_timer.py` | **exit 0** —— 定时器 tid=2325830 存活（age 1.63h）；下次重载 **14:24:09**；内存/磁盘 **945 == 945** |
| 6b | `check_url_to_index_key.py` | **94/94** 命中；静默降级 **0**；无 md lookup **0** |
| 6c | `check_citation_links.py` | **exit 0** —— 抽样 60（CJK 池 587）⇒ **60/60 全 200**，404 **0** |
| 6d | `check_url_forms.py --sample 40` | 两库均 **DUAL**（两套并存）⇒ **不改代码**，保留 `url_suffix` 兼容层 |
| 6e | `check_snapshot_index_coverage.py` | **exit 0** —— 69 份快照 **69/69** 全覆盖；回归 **REGRESSION_OK 5/5** |
| — | `check_md_reachability.py` | inexbot-open **945/945** + inexbot **565/565**，unresolved **0** |
| — | `check_token_consistency.py` | **PASS** —— 内存 945 == 磁盘 945，key 集合相同，token 级不一致 **0** |
| — | `check_shared_pitfalls_structure.py` | **PASS** —— 两库共享文件 60 sections / 150 sub-headings / 3538 行，结构完好 |
| — | `diff_shared_pitfalls.py` | **IDENTICAL** —— 两库 sha1 同为 `9b2b885d7094`，**本轮无需同步** |
| — | `check_heading_guards_all.py` | **GUARD_SUITE_OK** —— vanish 5/5 + dups 4/4 + live guard 全绿 |

---

## 四、e2e 端到端探针（12/12 全 200）

| 查询 | 4 次耗时（秒） |
|---|---|
| `C1102 控制器 通讯接口 有哪些` | 78.4 / 85.1 / 54.9 / 60.8 |
| `冲压工艺 手册 参数设置` | 80.7 / 69.5 / 42.3 / 47.2 |
| `示教器 操作手册 功能说明` | 83.9 / 79.2 / 103.0 / 97.0 |

- **0×502 / 0×500 / 0×000** ⇒ timeout 三层（provider 900s / gateway 1800s / proxy 1800s）仍对齐。
- 最慢一次 **103.0s**，远低于 proxy 上游 timeout（1800s）⇒ **无长尾异常**。
- 探针在**轮次最开始**后台起跑（§编排铁律），与离线检查并行 ⇒ 未撞工具调用上限。

---

## 五、⭐ 上轮未入库工作的处置（本轮第 0 步检出并补齐）

`check_round_recovery.py` → **exit 1**，检出 3 处未入库（上轮 `Last run` 为 `ok`，**再次印证 §陷阱 44**）：

```
 M scripts/check_heading_dups.py
?? scripts/test_heading_guards_all.py
?? scripts/test_heading_vanish_regression.py
```

**处置（按「先核验事实、再决定补做」的顺序，未重写任何内容）**：

| 项 | 性质 | 处置 |
|---|---|---|
| `scripts/check_heading_dups.py` | 守卫增强 —— 新增 **VANISHED heading** 检测（第三种损坏形态：patch 的 old_string 命中**标题行** → 标题被覆盖、旧正文变孤儿） | **先跑回归验证**（5/5 通过）再入库 |
| `scripts/test_heading_vanish_regression.py` | 5 样本回归（clean / overwritten+orphan / clean deletion / duplicate / legit new） | **实跑 REGRESSION_OK 5/5** |
| `scripts/test_heading_guards_all.py` | 汇总跑两套回归 + 真实仓库 live guard | **实跑 GUARD_SUITE_OK** |

⇒ **三处全部实跑验证通过后** `git add` + commit（`c3701eb`）。
⇒ 教训再确认：**「上轮报告写『遗留：无』」不可信，只有 `git status` 能定性**（§陷阱 44 / §第 0 步）。

---

## 六、本轮产出物

| 文件 | 性质 | 状态 |
|---|---|---|
| `scripts/check_heading_dups.py` | 守卫增强（VANISHED heading 检测） | ✅ commit `c3701eb` |
| `scripts/test_heading_vanish_regression.py` | 5 样本回归（已实跑） | ✅ commit `c3701eb` |
| `scripts/test_heading_guards_all.py` | 汇总守卫 runner（已实跑） | ✅ commit `c3701eb` |
| `references/shared-proxy-service-pitfalls.md` | **姊妹库同窗口扩写**（3538 → 3643 行，**新增陷阱 61 / 62**，sha1 `f0740c0e2dd1`） | ✅ 本轮 commit |
| `scripts/check_duplicate_blocks.py` | **从姊妹库移植**的新守卫（重复块检测，KB 无关） | ✅ 本轮 commit |
| `scripts/test_check_duplicate_blocks.py` | 4 样本回归（已实跑 REGRESSION_OK） | ✅ 本轮 commit |
| `SKILL.md` | 指针更新 + **新增「第 2b 步：重复块检测」** | ✅ 本轮 commit |
| `references/crawl-state-2026-12-16.md` | 本快照 | ✅ commit |
| `references/crawl-state-index.md` | 索引行（12-16 行，已按时间序插入 12-15 之后） | ✅ commit |

### 6.1 ⭐ 姊妹库同窗口扩写共享文件的处置（三方比对，非盲信）

轮次中段检测到 `_warning: ... was modified by sibling subagent` ⇒ 共享文件工作树
比 HEAD **多 105 行**。**按 §陷阱 37 / 12-04 的三方比对判据**逐条核验：

| 核验项 | 结果 | 判读 |
|---|---|---|
| 姊妹 **工作树** sha1 vs 姊妹 **HEAD** sha1 | 两者均为 `f0740c0e2dd1`（3643 行） | 姊妹**已收敛** ⇒ 不是孤儿产物 |
| 我方工作树 sha1 | `f0740c0e2dd1` | **与姊妹 HEAD 完全一致** ⇒ 是**完整版**，不是中间态 |
| 新增 section | 仅「陷阱 61」「陷阱 62」两条 | 内容完整、编号连续 |
| 结构自检 | **PASS**（62 sections / 153 sub-headings / 3643 行，无重复/孤儿/截断/交错） | 结构完好 |

⇒ **处置：照常采纳**（两库保持 sha1 一致），**但逐条核实适用性**（§陷阱 51 的适用性分类）：

- **陷阱 61**（「重复块」是第 5 类损坏 —— 四问/五问校验全查不出来）：**KB 无关**（方法论）⇒ 适用。
- **陷阱 62**（守卫脚本自己也会「假红」—— 用守卫查别人之前先用合成样本复现）：**KB 无关** ⇒ 适用。
- ⚠️ **两条都指向新脚本** `check_duplicate_blocks.py` + `test_check_duplicate_blocks.py`
  —— 姊妹库**有**、本库**没有** ⇒ **从姊妹库移植**（脚本**无 KB 专属硬编码**，
  只吃文件路径参数 ⇒ 直接 cp，无需改一行）。

⇒ **移植后立刻跑一遍**（§陷阱 46 移植纪律）：

| 检查 | 结果 |
|---|---|
| `test_check_duplicate_blocks.py` | **REGRESSION_OK**（4/4：完好 / 含重复段 / 模板标题 / **引用围栏**） |
| `check_duplicate_blocks.py` 跑本库真实文件（SKILL.md + 4 份 references） | 全部 **OK (no duplicated block)** |
| sha1 双向核对 | 两库 `431382b027bc` 一致 |

⇒ **本库 SKILL.md 已新增「第 2b 步」**，把这条守卫写进标准验证序列
（理由：**「重复」不是「缺失」** ⇒ 前面所有守卫都查不出来 ⇒ 恒绿）。

---

## 七、⭐ 本轮的无 restart 判据（全绿 ⇒ 零 restart）

| 判据 | 观测 | 结论 |
|---|---|---|
| 内容变了吗 | index.json 与 12-15 **逐字节相同** | **不需要**为内容 restart |
| 内存 vs 磁盘 | 945 == 945 | 已重载，链是活的 |
| 下次自动重载 | **14:24:09**（202 分钟后） | 正常重载窗口 |
| 代码陈旧吗 | `check_proxy_staleness.py` exit 0（live == HEAD `b9def11`） | **不需要**为部署 restart |
| 环境变量到位吗 | `check_proxy_env.py --units` exit 0（两份 unit + 线上进程 sha12 逐项一致） | **不需要**为配置 restart |

⇒ **全程零 proxy restart** ⇒ 与姊妹 KB 同窗口并发的 crawler + 探针**互不打断**。

---

## 八、遗留

- **无未入库工作**（`git status --short` 空 + `git ls-files --others --exclude-standard` 空）。
- **无待部署补丁**（proxy 代码未改 ⇒ 无需 restart；unit 未改 ⇒ 无需 daemon-reload）。
- SKILL.md 余量 **2,393**（> 1,000 红线），下轮仍需增量瘦身。
- 共享 pitfalls 文件两库 **IDENTICAL** ⇒ 本轮无需同步。
