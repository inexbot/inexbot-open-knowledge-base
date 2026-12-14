# 爬取快照 — 2026-12-14（open.inexbot.com 开放平台知识库）

> 轮次：**2026-12-14 11:00**（cron）｜仓库：`inexbot-open-knowledge-base`
> 姊妹 KB `inexbot-knowledge-base` 同窗口并发跑它自己的 crawler + 探针
> （日志名带 KB 后缀 `/tmp/crawler-inexbot-2026-12-14.log` / `/tmp/e2e-inexbot-2026-12-14.log`，互不覆盖）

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
| 耗时 | **5:32**（11:00:29 → 11:06:01） |
| **网络抓取次数** | **0**（日志 `✓` = 0） |
| index.json | **3,129,508 bytes**（sha256_12 `d8cd1a9a9e86`） |
| locale | zh=**589** / en=**178** / kr=**178** |
| verdict | **IDENTICAL** to 12-13（逐字节相同） |

### 上游零变更的三重判据（全部成立）

1. **docs 数 + 字节数双持平**：945 条 / 3,129,508 bytes，与 12-13 **逐字节相同**
   （sha256_12 `d8cd1a9a9e86` 两次一致）；
2. **爬取日志 `✓` 行数 = 0** ⇒ 全程零网络请求；
3. **`raw/` 最新 mtime = 2026-12-11 11:01**（`zh-04.上位机-03.Python-03.示例-03.进阶应用-04.servoJ关节流式控制.html`）
   ⇒ **早于**本轮爬取开始（12-14 11:00）⇒ 上游在本轮期间没动过。

⇒ 12-11 以来 **945 稳态已连续第 3 轮**（12-12 / 12-13 / 12-14），逐字节持平。

---

## 三、标准验证序列（全部 exit 0）

| # | 检查 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1**（检出上轮 4 处未入库 → 本轮补做，见 §五） |
| 0.5 | `measure_skill_md_chars.py` | 开局 **99,969** 字符（余量 **31** ⇒ 红线）⇒ 本轮先瘦身 |
| 1 | `check_crawl_state.py` | IDENTICAL，945 条 / 3,129,508 B |
| 2 | `check_index_hygiene.py` | 零宽 **0** / 空标题 **0** / 空 snippet **34**（上游空目录页）/ 幻影 token **0** / 旧 API 可达 **0** |
| 3 | `check_retrieval_chain.py` | 静默降级(==800) **0**；短正文(<200) 4 条（伺服报警页 md 实测 61–71 B ⇒ **上游占位页，正常**） |
| 4 | `check_proxy_health.py` | inexbot-open **945**（floor 945）/ inexbot **565**（floor 562）/ loaded=True |
| 5 | `check_e2e_request.py` | **12/12 全 200**（见 §四） |
| 6 | `check_proxy_env.py --units` | 5 个变量 / 两份 unit **sha12 逐项一致** ⇒ 补丁已上线 |
| 6b | `check_url_to_index_key.py` | **94/94** 命中；静默降级 **0** |
| 6c | `check_citation_links.py` | 抽样 **60**（cjk 池 587）⇒ **60/60 全 200**，404=0，网络错 0 |
| 6d | `check_url_forms.py` | **VERDICT: DUAL** ⇒ **不改代码**，保留 `url_suffix` 兼容层 |
| 6e | `check_snapshot_index_coverage.py` | **67/67** 全覆盖 |
| 7 | `check_proxy_staleness.py` | **exit 0**（live == HEAD ⇒ 不需 restart） |
| 8 | `check_reload_timer.py` | **exit 0**，下次自动重载 **12:23:38**，内存/磁盘同步 |
| — | `check_token_consistency.py` | 磁盘 945 / 内存 945，**token 级不一致 0** ⇒ PASS |
| — | `check_md_reachability.py` | inexbot-open **945/945** + inexbot **565/565**，unresolved 0 |
| — | `diff_shared_pitfalls.py` | 两库 **IDENTICAL**（sha1 `9b2b885d7094`，60 sections）⇒ **本轮无需同步** |
| — | `check_heading_dups.py` | 工作树 64 headings / HEAD 64 / **new: 0** |
| — | journal（按当前进程切片） | **Unknown key 0 / 500 = 0 / 502 = 0 / Traceback 0**；HTTP 200 = **339** |

---

## 四、端到端探针（12/12 全 200）

| 查询 | 4 次耗时 | 状态 |
|---|---|---|
| C1102 控制器 通讯接口 有哪些 | 37.9s / 67.2s / 83.3s / 50.3s | 200 ×4 |
| 冲压工艺 手册 参数设置 | 122.0s / 46.0s / 81.5s / **286.4s** | 200 ×4 |
| 示教器 操作手册 功能说明 | 165.4s / **386.1s** / 81.9s / 200.0s | 200 ×4 |

**12/12 succeeded**，范围 **37.9s – 386.1s**，**0×502 / 0×500 / 0×000**。
⇒ 最慢 386.1s **远低于** proxy 上游 timeout（1800s）⇒ 属**正常长尾**，非故障
（§12-08「长尾 ≠ 故障」判据：看有没有 502/500，不是看单次耗时长）。

---

## 五、🔴 §陷阱 44 第 23 次复现（本轮第 0 步检出）

12-13 那轮 `Last run` = **`error: RuntimeError:`**（报告正文写完被打断）
⇒ 其报告正文**没有「遗留」那一节** ⇒ **压根没点名自己留下的未入库处**。

第 0 步 `check_round_recovery.py` 检出 **4 处未入库**（全部落在已跟踪文件上，未跟踪 = 0）：

```
 M SKILL.md
 M references/cron-round-recovery-playbook.md
 M references/git-push-transport-recovery.md
 M references/skill-md-char-budget-governance.md
```

**逐条读 diff 判定有效性**（§trap44 处置纪律：**不要重写内容**）：

| 文件 | 判定 | 处置 |
|---|---|---|
| `SKILL.md` | 3 处新增段落（§陷阱 41 瘦身流程指针 + 回归 harness 坑 + `Empty reply from server` 新变体）—— **完整、语义闭合** | 补做入库 |
| `references/cron-round-recovery-playbook.md` | 新增 §七（报告正文没写完 ⇒ 无核验清单）+ §八（push 新变体）+ §九（一轮压 5 处） | 补做入库 |
| `references/git-push-transport-recovery.md` | 新增 §六（新变体 + 复探的作用 + 切 SSH 后必做两件事） | 补做入库 |
| `references/skill-md-char-budget-governance.md` | 新增 §十（一轮压 5 次的实测数据 + 压点脚本骨架 + 两个实操坑） | 补做入库 |

⇒ **无半截行事故**（`git diff` 的 `+` 侧成对闭合，无「只剩 `-` 没有 `+`」的行）
⇒ **不重写** ⇒ `git add -A` + commit。

⭐ **本轮再次印证 §陷阱 14 的「报告正文作废」判据**：
上轮报告正文里「已提交 / 遗留：无」的结论**不可信**，
但**磁盘上的内容全部有效** ⇒ **先核验事实、再决定补做**，不重写。

⭐ **「核验清单的来源」应该是 `git status`，不是「报告」**
（上轮报告没点名 ⇒ 若只按「报告点名的每个新增物」逐个核验，**一条都查不到**）
—— 这条已写进 `references/cron-round-recovery-playbook.md` §七。

---

## 六、⚠️ §陷阱 41 / 53 字符预算：第 6 次治理（本轮**开局余量仅 31 字符**）

`measure_skill_md_chars.py` 开局读数 **99,969 / 100,000** ⇒ **余量 31 字符（红线）**
⇒ 任何净增写入都会被 `skill_manage patch` 直接拒绝（§陷阱 53）。

⇒ 本轮先瘦身（**19 处压点，分 3 批，全部为「详情已在 references/ 里」的复述→指针**）：

| 批次 | 压点数 | 省 |
|---|---|---|
| ① 增长演进链 + SDK 下载 + policy wrapper + locale sidebar + policy 升级 + SDK API 陷阱 | 6 | **260** |
| ② retrieve.py 字段名 + 增量爬虫盲区 + verdict 三态 + restart 对策 + 基线漂移 + policy 收尾 | 6 | **63** |
| ③ policy rm 条 + docs 数对不上 + VitePress v2 ×2 + 硬件型号 + pkill 禁令 + 精准失效 | 7 | **138** |
| **合计** | **19** | **461** |

⇒ **99,969 → 99,508 字符**（余量 **492**）。

**压点纪律（三条，全部遵守）**：
1. **压前先断言详情还在 `references/` 里** —— 本轮逐条 grep 验证锚点存在
   （`sdk-download-locations.md` 含 `inexbot-sdk`/`RTL-24.03`/`12.相关下载`/
   `sdk-api-gotchas.md` 含 `NRC_GetRobotTypeConfig`/`logicGroup`/
   `crawl-state-index.md` 含 `944`/`945`/`dev-wk`/`servoJ`）⇒ **零信息损失**；
2. **一脚本一批、先全部校验再统一写盘**（§十 坑②：一次改多处中途失败 ⇒ 全盘皆输）；
3. **原子写**（`Path(str(p)+".tmp")` + `os.replace`）—— §陷阱 60：
   `Path.write_text()` 先截断后编码，编码失败会留 0 字节文件。

**压后三项核验**：`check_heading_dups.py` → 工作树/HEAD 均 **64 headings，new: 0**；
代码围栏配平；被引用的 `references/*.md` 全部存在。

⚠️ **下一轮开局若余量仍 < 1,000 ⇒ 继续瘦**（本轮压 19 处只换来 461 字符，
说明「每轮净增 ≈ 400–500 字符」是常态 ⇒ **每轮都要压**，不能压一轮松一轮）。

---

## 七、⭐ 全程零 proxy restart（判据齐全）

| 判据 | 结果 |
|---|---|
| 内容判据（爬前 `check_proxy_health.py`） | 爬前已是 **945** ⇒ 爬后必然是 ⇒ **不需要 restart** |
| 重载链 | `check_reload_timer.py` **exit 0**，定时器 tid=2302244，下次自动重载 **12:23:38**，内存 945 == 磁盘 945 |
| 代码新鲜度 | `check_proxy_staleness.py` **exit 0**（live PID 2164824，live source == HEAD `b9def11` ⇒ 行为等价） |
| 环境变量 | `check_proxy_env.py --units` 5 变量 / 两份 unit **sha12 逐项一致** |
| journal | 按当前进程切片：**0×500 / 0×502 / 0 Traceback** |

⇒ **本轮零 restart** ⇒ 与姊妹库同窗口并发的 crawler + 探针**互不打断**
（姊妹的探针拿到 12/12 全 200，本库的也是 12/12 全 200）。

---

## 八、判读备注

- **`.html` 形态 404（5 条）**：全部落在**目录页**（`/zh/10.HAL/04.参考/`、
  `/zh/06.控制器/04.参考/控制器报错码/`、`/zh/08.ROS/01.ROS-1/01.文档/` 等）
  ⇒ 本库走**裸路径路由**（目录页裸路径带尾斜杠）⇒ **属正常**，不是上游收紧。
  `check_url_forms.py` 判 **DUAL** ⇒ **不改代码**，保留 `url_suffix` 兼容层
  （形态收紧才修；放宽时**绝不**删兼容层 —— 上游形态反复漂移）。
- **md/ 目录 2,078 个文件**（1,900 个 locale 前缀 + **178 个无前缀死缓存**）：
  旧版 `slugify()` 不加 locale 前缀留下的孤儿，**不在 index ⇒ 不可达、无副作用**
  ⇒ 保留，不清理。
- **34 条空 snippet**：上游空目录页（属上游本来如此），**只能补标题**，不是 bug。

---

## 九、本轮产物清单（收尾必须逐个核验在 `git log` 里）

| 新增/修改物 | 已入库 |
|---|---|
| `references/crawl-state-2026-12-14.md`（本文件） | ⬜ 待 commit |
| `references/crawl-state-index.md`（新增 12-14 索引行 + 演进链追加） | ⬜ 待 commit |
| `SKILL.md`（19 处瘦身 + 最新一轮指针换成本文件） | ⬜ 待 commit |
| `references/cron-round-recovery-playbook.md`（上轮遗留） | ⬜ 待 commit |
| `references/git-push-transport-recovery.md`（上轮遗留） | ⬜ 待 commit |
| `references/skill-md-char-budget-governance.md`（上轮遗留） | ⬜ 待 commit |
| `references/.index-snapshot.json`（`check_crawl_state.py` 自动刷新，良性） | ⬜ 待 commit |

⇒ 收尾核验：`git status --short` 空 + `git ls-files --others --exclude-standard` 空
+ `git merge-base --is-ancestor <commit> refs/remotes/sshcheck/main`。
