# 2026-12-30 爬取快照（inexbot-open 开放平台知识库）

> 📌 **姊妹 KB 同源**：本文件与姊妹 skill 的
> `inexbot-knowledge-base/references/crawl-state-2026-12-30.md` 内容相关但**各自独立**
> （两库站点不同、指标不同）。

---

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取目标 | https://open.inexbot.com → `~/.hermes/kb/inexbot-open/` |
| 起点 | 2026-12-30 11:01:57 |
| 耗时 | **4:54.8**（0 次网络抓取 ⇒ 常态区间） |
| crawler 结果 | **945 / 945 成功** |
| index.json | **945** entries / **3,129,508 bytes**（mtime 2026-12-30 11:06:52） |
| sha256_12 | `d8cd1a9a9e86`（sha1 `607c9fa2b702`） |
| 判读 | **IDENTICAL** —— 与 12-29 逐字节相同（sha256 亦相同） |
| locale | zh=589 / en=178 / kr=178 |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0） |
| md 重写 / raw 重写 | **0 / 0**（`md/` 与 `raw/` 最新 mtime 均停在 **12-11 11:01**，非今天） |

⇒ **连续第 18 轮**（12-13 … 12-30）index.json **逐字节相同**（3,129,508 B）
⇒ **上游零变更**（三重判据全中：docs+字节双持平 / 日志 `✓`=0 / `md/`+`raw/` 今日 mtime = 0 个文件）。

---

## 二、轮次第 0 步：上一轮未入库工作核验（§陷阱 44）

`check_round_recovery.py` → **exit 0**：

```
HEAD              : 92b40acc3a35
remote (matched)  : 92b40acc3a35  via refs/remotes/sshcheck/main
HEAD in remote    : True
dirty entries     : 0
untracked files   : 0
```

⚠️ **上一轮（12-29）`Last run` = `error: RuntimeError: HTTP 429`（Token Plan 用量上限）**
⇒ 按 §陷阱 14，该轮**报告正文**里的「已提交」结论**一律作废**；
但按 §陷阱 14 的姊妹修正（11-28 / 12-13 / 12-21 实测）：**「带 `error:`」≠「工作没入库」**
⇒ **先核事实，再决定要不要补做**（别重写内容）。

⇒ **本轮独立核验结论：工作树干净（dirty 0 / untracked 0）、HEAD `92b40ac` == 远端**
⇒ **无需补做**（§陷阱 14 判读表「上轮带 error: + 独立核验干净 ⇒ 不必补做」）。

⭐ **元教训（第 31+ 次复现）**：`Last run` 的状态码**不能**用来定性工作是否入库
⇒ §陷阱 44 要求「第 0 步无条件跑」，正是因为**结论只能由 `git status` 定性**。

---

## 三、标准验证序列（本轮全绿）

| 步 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 0** —— 上轮工作已入库，无需补做 |
| 1 | `check_crawl_state.py` | **IDENTICAL** —— 945 entries / 3,129,508 bytes；locale zh=589 / en=178 / kr=178；md 2078（1900 locale-prefixed + 178 stale bare） |
| 2 | `check_index_hygiene.py` | **exit 0** —— 零宽 **0** / 空标题 **0** / 空 snippet **34**（= 上游空目录页，正常）/ 幻影 token `cppset_tool_hand_number` index 可达 **0** / 旧 API `star_servo_...` index 可达 **0** |
| 2b | `check_duplicate_blocks.py` | **exit 0**（**绝对路径** —— 见 §四） |
| 2b' | `test_check_duplicate_blocks.py` | **REGRESSION_OK**（4 样本：完好 0 / 损坏 1 / 重复 boilerplate 0 / QUOTED_FENCE 0） |
| 2c | `check_mass_deletion.py --kb inexbot-open` | **PASS** —— 工作树 vs HEAD **+0 / -0** lines；64 traps / 3775 lines / 112,657 chars |
| 2c' | `check_skill_md_integrity.py --skill-dir $SK` | **四问全过** —— frontmatter 完整 / 表格行 0 畸形 / 快照 **85** 个在盘 / 被引用 reference **41 个全部存在**；字符数 98,964（余量 1,036，`[WARN] 接近上限`） |
| 3 | `check_retrieval_chain.py` | **exit 0** —— 静默降级(==800) **0**；短正文(<200) **4**（= **姊妹库** 4 个一行伺服报警占位页 `0x0051/0x000B/0x0050/0x0008`，上游本就是一行，非本库故障）；本库条目 snippet 长 2844–4000（正文命中） |
| 3' | `check_url_to_index_key.py` | **exit 0** —— **96/96** 命中；静默降级 **0**；no-md **0**（39 条全文命中 / 57 条命中 4000 字符上限） |
| 3'' | `check_token_consistency.py` | **PASS** —— 磁盘 945 / 内存 945 / key 集合相同 / token 级不一致 **0** |
| 3''' | `check_md_reachability.py` | **exit 0** —— inexbot-open **945/945** 可达；inexbot **604/604** 可达；unresolved **0** |
| 4 | `check_proxy_health.py` | **exit 0** —— inexbot-open 945（floor 945）+ inexbot 604（floor 562），均 `loaded=True` |
| 4b | `check_proxy_env.py --units` | **exit 0** —— 5 个环境变量（`PROXY_PORT` / `HERMES_URL` / `HERMES_API_KEY` / `SKILL_NAME` / `HERMES_TIMEOUT`）在**线上进程 environ / 代码默认值 / `/etc` 部署版 unit / repo 模板 unit** 四处 sha12 逐项一致 |
| 5 | `check_e2e_request.py` | **12/12 全 200** —— 见 §六 |
| 6e | `check_shared_file_sync.py` | **exit 0** —— 共享文件 in sync（`shared-proxy-service-pitfalls.md` sha12 `4405749ba57d` / 112,657 chars；`batch-rewrite-safety.md` 仅**视角措辞**差异 ⇒ 按 §陷阱 49 **不 cp**） |
| 6e' | `test_shared_file_sync_regression.py` | **REGRESSION_OK 5/5** |
| 6f | `check_snapshot_index_coverage.py` | **exit 0** —— **84** 个快照**全部有索引行**（84/84） |
| 6f' | `test_snapshot_index_coverage.py` | **REGRESSION_OK**（case1/2/3/4/5 均为预期） |
| 7 | `check_heading_dups.py --repo $SK` | **exit 0** —— 无重复标题 |
| 7' | `test_heading_dups_regression.py` | **PASS**（4 方向） |
| 8 | `check_shared_pitfalls_structure.py --file ...` | **exit 0** —— 64 sections / 153 sub-headings / 3774 行；无重复/孤儿/截断/交错 |
| 8' | `test_shared_pitfalls_structure.py` | **exit 0**（含损坏样本能报 `DUPLICATE_BLOCK`） |
| 9 | `check_reload_timer.py` | **exit 0** —— 定时器线程 tid=2503495（age 2.58h）；上次触发 **08:27:37**、**下次重载 13:27:37**；内存 945 == 磁盘 945 **已同步** |
| 10 | `check_proxy_staleness.py` | **exit 0** —— live PID 2164824 == HEAD `b9def11` ⇒ **不需 restart** |
| — | journal 按进程切片 | **0×500 / 0×502 / 0×Traceback**（自 2026-12-03 11:20:45 进程启动起；末 6 行 `POST /v1/chat/completions` 全 **200**） |

---

## 四、⭐ 本轮复验「路径基准」判据（连续第 3 轮无复发）

第 2b / 7 步（吃**位置参数**的守卫）本轮**主动用绝对路径**执行：

```bash
/usr/bin/python3 $SK/scripts/check_duplicate_blocks.py $SK/SKILL.md $SK/references/*.md
/usr/bin/python3 $SK/scripts/check_heading_dups.py --repo $SK
```

⇒ **exit 0**（120 个文件全 OK），**未出现 12-27 / 12-28 的假红**。

⭐ **判据**：守卫的输入路径必须是**绝对路径**或**显式 `cd` 到目标仓库后再用相对路径**
⇒ 相对路径的展开基准 = 调用时的 CWD
⇒ 症状有二：**① 静默跳过目标** / **② 假红报出别库的文件**
⇒ 第一反应是「**修路径基准**」而不是「修文件」；
自检：`git ls-files --error-unmatch <被报文件>` 报 `did not match` ⇒ 不是本库文件 ⇒ 路径基准错。

⭐⭐ **「吃位置参数」vs「吃路径参数」的分野（本轮再次确认）**：
`check_duplicate_blocks.py` / `check_heading_dups.py` 吃**位置参数** ⇒ **必须** `cd` 或绝对路径兜底；
`check_mass_deletion.py` / `check_skill_md_integrity.py` 吃**路径参数** ⇒ 不受 CWD 影响
⇒ 统一成「**守卫一律用绝对路径**」比「记住要 `cd`」更可靠。

---

## 五、⭐ 全程零 proxy restart（判定依据）

1. **内容没变** ⇒ 无需为内容 restart（12-29 已逐字节相同 ⇒ 本轮同样）；
2. **proxy 代码没变** ⇒ `check_proxy_staleness.py` **exit 0**（live PID 2164824 == HEAD `b9def11`）；
3. **unit / env 没变** ⇒ `check_proxy_env.py --units` **exit 0**；
4. **重载链活着且内存已同步** ⇒ `check_reload_timer.py` **exit 0**（945 == 945）。

⇒ **本轮不执行任何 `systemctl restart`** ⇒ 与姊妹库同窗口并发的 crawler + 探针互不打断
（本库 `/tmp/open-crawl-20261230.log` / `/tmp/e2e-open-2026-12-30.log`；
姊妹库 `/tmp/crawl-inexbot-2026-12-30.log` / `/tmp/e2e-2026-12-30.log` —— **文件名带 KB 名后缀，两库不覆盖**）。

⭐ **本轮并发的实测时间线**（两库同窗口，**互不打断**）：
本库 crawler 11:01:57 起 / 11:06:52 止（4:54.8）；
姊妹库 crawler 11:01:0x 起（`ps` 可见 PID 2504280）；
本库 e2e 11:01:5x 起（**轮次最开始即后台起跑**，§编排铁律）；
姊妹库 e2e 11:03:0x 起。

⭐ **本轮抓到一个 §陷阱 14 的变体**：`/tmp/run_open_crawl.sh` 写入时返回
`_warning: ... was modified by sibling subagent ...` ⇒ **姊妹 KB 的 agent 在同一时刻写了同名脚本**。
处置：内容逐字相同（**同源同内容，覆盖无害**），但**本轮改用带 KB 名 + 日期后缀的
`/tmp/run_open_crawl_openkb_20261230.sh`** ⇒ 从根上消除两库互相覆盖的风险
（SKILL.md「爬虫」节已写明「两个 KB 的 cron 若共用同名 `/tmp` 脚本，互相覆盖是真实风险」）。

---

## 六、e2e 端到端探针（12/12 全 200）

- 探针：`/usr/bin/python3 $SK/scripts/check_e2e_request.py`
- 日志：`/tmp/e2e-open-2026-12-30.log`
- runs/query = 4，client timeout = **1860s**（> proxy 上游 1800s）
- 编排：**轮次最开始即后台起跑**（§编排铁律）⇒ 未撞工具调用上限
- 前置检查：起跑前 `ps` 确认**无其它 probe 在飞** ⇒ 502 判定不被并发污染

| 查询 | 次数 | 状态码 | 耗时（s） |
|---|---|---|---|
| `C1102 控制器 通讯接口 有哪些` | 4 | **200 ×4** | 74.8 / 57.4 / 61.5 / 76.0 |
| `冲压工艺 手册 参数设置` | 4 | **200 ×4** | 81.2 / 60.5 / 108.4 / 84.5 |
| `示教器 操作手册 功能说明` | 4 | **200 ×4** | 208.9 / **424.4** / 203.1 / 285.1 |

⇒ **12/12 成功，0×502 / 0×500 / 0×000**
⇒ 耗时区间 **57.4s – 424.4s**（总计 1,725.8s ≈ 28.8 min）
⇒ ⭐ **长尾判读**：`示教器 操作手册 功能说明` 4 次分别为 208.9 / 424.4 / 203.1 / 285.1s，
**同一条查询内部差 2 倍**，但**全部远低于 proxy 上游 timeout（1800s）**、**未触发 502**
⇒ 判为**正常长尾**（§「长尾 ≠ 故障」：判据是「有没有 502/500」，不是「单次耗时长」）
⇒ 同样**不是**客户端 timeout 给小了（1860s > 1800s ⇒ 假 `000` 不成立，本轮也确无 000）。

---

## 七、字符预算

- 开局：**98,964 字符 / 余量 1,036**（< 1,000 安全线之上，但**不宽裕** ⇒ 写入需谨慎）
- 处置：见 §八。

---

## 八、⭐ 本轮压点（遵守 §「压点要顺手校验当前值」）

⇒ 压点前先核对被压段落里的**每个当前值**与**脚本常量**是否一致：

| 项 | 文档里的值 | 实测 | 处置 |
|---|---|---|---|
| floor（inexbot-open） | 945 | `check_proxy_health.py` 输出 945 | ✅ 一致 |
| floor（inexbot） | 562 | 输出 **604**（≥ floor） | ✅ 一致（良性增长） |
| 「连续第 N 轮」 | 17（12-29） | 本轮 **18**（12-13 … 12-30） | ✅ 已更新 |
| 快照文件数 | — | **84** 在盘（`check_snapshot_index_coverage.py` 实时输出） | ✅ 以脚本输出为准 |
| 字符预算余量 | 1,036 | `measure_skill_md_chars.py` | ✅ 已核 |

⭐ **判据（§九之五 的第 4 种形态「计数与它自己枚举的范围矛盾」）**：
「连续第 N 轮」这个**计数**必须与它**枚举的日期范围**一致
⇒ 本轮 18 轮 ↔ 12-13 … 12-30（跨度 18 天）✅。

⭐⭐ **本轮发现「姊妹库 floor 值与实测分叉」的处置**：`check_proxy_health.py` 的
inexbot floor = **562**，而实测（磁盘 + 内存）= **604**
⇒ 属**良性增长**（≥ floor 即可），**不 patch 上限**
—— 因为 §「floor + target 双阈值」判据里 floor 是**下限**不是**期望值**
⇒ 若把 floor 往上 patch 到 604，则「重载窗口内内存落后于磁盘」会被误报成故障（§陷阱 47 的镜像）。

---

## 九、本轮新增物（§陷阱 44 —— 报告点名的每个新增物必须先入库）

| 新增物 | 路径 |
|---|---|
| 本轮爬取快照 | `references/crawl-state-2026-12-30.md` |
| 索引表登记行 | `references/crawl-state-index.md`（表尾追加 `12-30` 行） |

⇒ **收尾必须逐个核验**：`git cat-file -e HEAD:<path>` + `git status --short` 空
+ `git ls-files --others --exclude-standard` 空 + `merge-base --is-ancestor`。

---

## 十、遗留

- **无功能遗留**（全部守卫全绿、零 restart、零未入库）。
- 无本轮新增脚本（未新增任何 `scripts/` 文件 ⇒ 无「移植后当场跑一遍」义务）。
