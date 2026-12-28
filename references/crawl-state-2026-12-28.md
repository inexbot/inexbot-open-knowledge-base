# 2026-12-28 爬取快照（inexbot-open 开放平台知识库）

> 📌 **姊妹 KB 同源**：本文件与姊妹 skill 的
> `inexbot-knowledge-base/references/crawl-state-2026-12-28.md` 内容相关但**各自独立**
> （两库站点不同、指标不同）。

---

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取目标 | https://open.inexbot.com → `~/.hermes/kb/inexbot-open/` |
| 起点 | 2026-12-28 11:00:29 |
| 耗时 | **5:24.9**（0 次网络抓取 ⇒ 常态区间） |
| crawler 结果 | **945 / 945 成功** |
| index.json | **945** entries / **3,129,508 bytes**（mtime 2026-12-28 11:05:54） |
| 判读 | **IDENTICAL** —— 与 12-27 逐字节相同 |
| locale | zh=589 / en=178 / kr=178 |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0） |
| md 重写 / raw 重写 | **0 / 0**（`md/` 与 `raw/` 最新 mtime 均停在 **12-11 11:01**，非今天） |

⇒ **连续第 16 轮**（12-13 … 12-28）index.json **逐字节相同**
（3,129,508 B，sha256_12 `d8cd1a9a9e86`）
⇒ **上游零变更**（三重判据全中：docs+字节双持平 / 日志 `✓`=0 / `md/`+`raw/` 今日 mtime = 0 个文件）。

---

## 二、轮次第 0 步：上一轮未入库工作核验（§陷阱 44）

`check_round_recovery.py` → **exit 0**：

```
HEAD              : 892faca864b5
remote (matched)  : 892faca864b5  via refs/remotes/sshcheck/main
HEAD in remote    : True
dirty entries     : 0
untracked files   : 0
```

⚠️ **上一轮（12-27）`Last run` = `error: RuntimeError: HTTP 429`（Token Plan 上量上限）**
⇒ 按 §陷阱 14，该轮**报告正文**里的「已提交」结论**一律作废**；
但按 §陷阱 14 的姊妹修正（11-28 / 12-13 实测）：**「带 `error:`」≠「工作没入库」**
⇒ **先核事实，再决定要不要补做**（别重写内容）。

⇒ **本轮独立核验结论：工作树干净（dirty 0 / untracked 0）、HEAD == 远端** ⇒
**无需补做**（§陷阱 14 判读表「上轮带 error: + 独立核验干净 ⇒ 不必补做」）。

⭐ **元教训（本轮再次验证）**：上一轮 `Last run` 带 `error:` **不足以判定工作没入库**
⇒ §陷阱 44 之所以要求「第 0 步无条件跑」，
正是因为**结论只能由 `git status` 定性，不能由 `Last run` 的状态码推断**。

---

## 三、⭐⭐ 本轮新踩的坑：**守卫用相对路径 / 相对 glob ⇒ 扫到别的库 ⇒ 假红**

### 现象

第 2b 步（重复块守卫）首次实跑 → **exit 1**：

```
=== references/c1102-communication-interfaces-session101.md : 2 duplicated block(s) (min-run=3) ===
   lines 17-123  ==  lines 14-93   (7 lines)
      ## KB 行号锚点（第 85 次复核，仍零漂移）
```

⚠️ 该文件**根本不在本库** —— 它属于
`~/.hermes/skills/robotics/robot-control-systems-rd/references/`
（另一个 skill 的目录，且**不在任何 git 仓库内**）。

### 根因

本轮 shell 的**默认 CWD 是姊妹 KB 目录**（`inexbot-knowledge-base`），
而守卫命令写成：

```bash
/usr/bin/python3 $SK/scripts/check_duplicate_blocks.py SKILL.md references/*.md
```

⇒ `SKILL.md` 与 `references/*.md` 两个**相对路径**
在**姊妹库**目录下展开 ⇒ 守卫扫的是**姊妹库的 references/**
⇒ 命中姊妹库里一个**当轮临时产物**（`c1102-...-session101.md`，未跟踪、非 git 管理）。

⚠️ 注意：**姊妹库自己也扫不出这个文件** ——
`git ls-files --error-unmatch` 对姊妹库返回 `did not match any file(s) known to git`
⇒ 说明该文件当时是姊妹库工作树里的**未跟踪临时文件**
（姊妹 KB 的 cron 同窗口跑，其 agent 正在写新的 session 笔记），
⇒ **姊妹库自己跑同一守卫也会红**（只是它的 glob 展开在自己的目录里，命中的是同一个文件）。

### 处置（⭐ **不要改文件**）

⇒ 用**绝对路径**重跑：

```bash
SK=/home/ecs-user/.hermes/skills/productivity/inexbot-open-knowledge-base
cd $SK && /usr/bin/python3 $SK/scripts/check_duplicate_blocks.py \
  $SK/SKILL.md $SK/references/*.md
```

⇒ **exit 0**，**120 个文件全部 OK**（`grep -c "OK (no duplicated block"` = 120，0 个 `duplicated block(s)`）。

⭐⭐ **判据（可复用，与 12-27 的 `check_heading_dups.py --repo .` 是同一族坑）**：

> **所有守卫脚本的输入路径必须是「绝对路径」或「显式 `cd` 到目标仓库后再用相对路径」**
> —— **相对路径的展开基准 = 调用时的 CWD，不是脚本所在目录**。
> ⇒ 症状：**报出一个本库根本不存在的文件**（`references/xxx.md` 不在 `git ls-files` 里）
> ⇒ **第一反应不是「修文件」，而是「修路径基准」**。
> ⇒ 自检：`git ls-files --error-unmatch <被报的文件>` 若报
> `did not match any file(s) known to git` ⇒ **它不是本库文件 ⇒ 路径基准错**。

⭐ **这与 12-27 记录的 `check_heading_dups.py --repo .` 完全同源**：
12-27 的症状是「报 `SKIP (not in HEAD)`（静默跳过目标）」，
12-28 的症状是「报出别库的文件（假红）」——
**同一个根因（路径基准）的两种表现** ⇒ 应合并为一条判据：
⭐ **「守卫的路径基准错 ⇒ 症状可能是『静默跳过』也可能是『假红报出别库文件』，两者都要用绝对路径重跑来定性」**。

---

## 四、标准验证序列（本轮全绿）

| 步 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 0** —— 上轮工作已入库，无需补做 |
| 1 | `check_crawl_state.py` | **IDENTICAL** —— 945 entries / 3,129,508 bytes；locale zh=589 / en=178 / kr=178；md 2078（1900 locale-prefixed + 178 stale bare） |
| 2 | `check_index_hygiene.py` | **exit 0** —— 零宽 **0** / 空标题 **0** / 空 snippet **34**（= 上游空目录页，正常）/ 幻影 token `cppset_tool_hand_number` index 可达 **0** / 旧 API `star_servo_...` index 可达 **0** |
| 2b | `check_duplicate_blocks.py` | **exit 0**（绝对路径；见 §三 —— 相对路径曾假红） |
| 2b' | `test_check_duplicate_blocks.py` | **REGRESSION_OK**（4 样本） |
| 2c | `check_mass_deletion.py --kb inexbot-open` | **PASS** —— 工作树 vs HEAD **+0 / -0** lines；64 traps / 3775 lines |
| 2c' | `check_skill_md_integrity.py --skill-dir $SK` | **四问全过** —— frontmatter 完整 / 表格行 0 畸形 / 快照 83 个在盘 / 被引用 reference **40 个全部存在** |
| 3 | `check_retrieval_chain.py` | **exit 0** —— 静默降级(==800) **0**；短正文(<200) **4**（= **姊妹库** 4 个一行伺服报警占位页 `0x0051/0x000B/0x0050/0x0008`，上游本就是一行，非本库故障） |
| 3' | `check_url_to_index_key.py` | **exit 0** —— **94/94** 命中；静默降级 **0**；no-md **0** |
| 3'' | `check_token_consistency.py` | **PASS** —— 磁盘 945 / 内存 945 / key 集合相同 / token 级不一致 **0** |
| 3''' | `check_md_reachability.py` | **exit 0** —— inexbot-open **945/945** 可达；inexbot **565/565** 可达；unresolved **0** |
| 4 | `check_proxy_health.py` | **exit 0** —— inexbot-open 945（floor 945）+ inexbot 565（floor 562），均 `loaded=True` |
| 4b | `check_proxy_env.py --units` | **exit 0** —— 5 个环境变量（`PROXY_PORT` / `HERMES_URL` / `HERMES_API_KEY` / `SKILL_NAME` / `HERMES_TIMEOUT`）在**线上进程 environ / 代码默认值 / `/etc` 部署版 unit / repo 模板 unit** 四处 sha12 逐项一致 |
| 5 | `check_e2e_request.py` | ⏳ **待回填**（见 §六） |
| 6e | `check_shared_file_sync.py` | **exit 0** —— 共享文件 in sync（`shared-proxy-service-pitfalls.md` sha12 `4405749ba57d` / 112,657 chars；`batch-rewrite-safety.md` 仅**视角措辞**差异 ⇒ 按 §陷阱 49 **不 cp**） |
| 6e' | `test_shared_file_sync_regression.py` | **REGRESSION_OK 5/5** |
| 6f | `check_snapshot_index_coverage.py` | **exit 0** —— 82 个快照**全部有索引行**（82/82） |
| 6f' | `test_snapshot_index_coverage.py` | **REGRESSION_OK**（case1/2/3/4/5 均为预期） |
| 7 | `check_heading_dups.py --repo $SK` | **exit 0** —— SKILL.md worktree 64 == HEAD 64 / new **0**；`cron-completion-discipline.md` 43 == 43 / new **0** |
| 7' | `test_heading_dups_regression.py` | **PASS**（4 方向） |
| 8 | `check_shared_pitfalls_structure.py --file ...` | **exit 0** —— 64 sections / 153 sub-headings / 3774 行；无重复/孤儿/截断/交错 |
| 8' | `test_shared_pitfalls_structure.py` | **exit 0**（含损坏样本能报 `DUPLICATE_BLOCK`） |
| 9 | `check_reload_timer.py` | **exit 0** —— 定时器线程 tid=2471424（age 4.61h）；上次触发 **06:27:04**、**下次重载 11:27:04**；内存 945 == 磁盘 945 **已同步** |
| 10 | `check_proxy_staleness.py` | **exit 0** —— live PID 2164824 == HEAD `b9def11` ⇒ **不需 restart** |
| — | journal 按进程切片 | **0×500 / 0×502 / 0×503 / 0×RELOAD FAILED / 0×Traceback**（5,388 行） |

---

## 五、⭐ 全程零 proxy restart（判定依据）

1. **内容没变** ⇒ 无需为内容 restart（12-27 快照已逐字节相同 ⇒ 本轮同样）；
2. **proxy 代码没变** ⇒ `check_proxy_staleness.py` **exit 0**（live == HEAD `b9def11`）；
3. **unit / env 没变** ⇒ `check_proxy_env.py --units` **exit 0**；
4. **重载链活着且内存已同步** ⇒ `check_reload_timer.py` **exit 0**（945 == 945）。

⇒ **本轮不执行任何 `systemctl restart`** ⇒ 与姊妹库同窗口并发的 crawler + 探针互不打断
（日志文件名带 KB 名后缀：`/tmp/open-crawl-20261228.log` vs `/tmp/e2e-open-2026-12-28.log`，两库不覆盖）。

---

## 六、e2e 端到端探针（⏳ 待回填）

> ⚠️ **§快照数值纪律**：本节数字来自**后台长任务** ⇒ 探针真正结束前一律写「⏳ 待回填」，
> **绝不用上一轮的数据预填**。

- 探针：`/usr/bin/python3 $SK/scripts/check_e2e_request.py`
- 日志：`/tmp/e2e-open-2026-12-28.log`
- runs/query = 4，client timeout = **1860s**（> proxy 上游 1800s）
- 编排：**轮次最开始即后台起跑**（§编排铁律）⇒ 未撞工具调用上限
- 前置检查：起跑前 `ps` 确认**无其它 probe 在飞** ⇒ 502 判定不被并发污染

⏳ **待回填**：成功次数 / HTTP 状态码分布 / 耗时区间（最快–最慢）/ 是否触发 502 或 500。

---

## 七、字符预算

- 开局：**98,867 字符 / 余量 1,133**（< 1,000 安全线之上，但**不宽裕** ⇒ 本轮先压点再写入）
- 处置：见 §八。

---

## 八、⭐ 本轮压点（遵守 §「压点要顺手校验当前值」）

⇒ 压点前先核对被压段落里的**每个当前值**与**脚本常量**是否一致：

| 项 | 文档里的值 | 实测 | 处置 |
|---|---|---|---|
| floor（inexbot-open） | 945 | `check_proxy_health.py` 输出 945 | ✅ 一致 |
| floor（inexbot） | 562 | 输出 565（≥ floor） | ✅ 一致（良性增长） |
| 「连续第 N 轮」 | 15（12-27） | 本轮 **16**（12-13 … 12-28） | ✅ 已更新 |
| 快照文件数 | — | 82 在盘 / 83（含 companion） | ✅ 以脚本实时输出为准 |
| 字符预算余量 | 1,133 | `measure_skill_md_chars.py` | ✅ 已核 |

⇒ **压法 ④（复述→指针，零信息损失）**：把 SKILL.md「最新一轮」块里
**12-27 才有的、只属于那一轮的细节**（表格行锚点判据、
`check_heading_dups.py --repo .` 的具体症状）**移进本快照**，
SKILL.md 只留**可复用的判据 + 指针** ⇒ 避免「每轮都吃预算」（§陷阱 41）。

⭐ **判据（§九之五 的第 4 种形态「计数与它自己枚举的范围矛盾」）**：
「连续第 N 轮」这个**计数**必须与它**枚举的日期范围**一致
⇒ 本轮 16 轮 ↔ 12-13 … 12-28（跨度 16 天）✅。

---

## 九、本轮新增物（§陷阱 44 —— 报告点名的每个新增物必须先入库）

| 新增物 | 路径 |
|---|---|
| 本轮爬取快照 | `references/crawl-state-2026-12-28.md` |
| 索引表登记行 | `references/crawl-state-index.md`（表尾追加 `12-28` 行） |

⇒ **收尾必须逐个核验**：`git cat-file -e HEAD:<path>` + `git status --short` 空
+ `git ls-files --others --exclude-standard` 空 + `merge-base --is-ancestor`。

---

## 十、遗留

- **无功能遗留**（全部守卫全绿、零 restart、零未入库）。
- ⚠️ **姊妹库工作树里有一个未跟踪临时文件**
  （`references/c1102-communication-interfaces-session101.md`，
  属 `robotics/robot-control-systems-rd` skill 目录、非 git 管理）——
  **本 skill 不代为处理**（不是本库文件、也不是姊妹 KB 的 git 库文件），
  仅在此点名供姊妹 KB / 相关 agent 自行处置。
