# 12-21 爬取快照（inexbot-open）

> ⚠️ **本快照里凡是来自「后台长任务」的数字（e2e 探针的耗时/状态码/次数），
> 一律先写「⏳ 待回填」；等任务真正结束再回填** —— §快照数值纪律
> （`references/snapshot-numeric-discipline.md`）。
> **绝不允许**用「上一轮的数据」或「看起来合理的值」预填。

## 一、爬取结果

| 项目 | 值 |
|---|---|
| 站点 | https://open.inexbot.com |
| 发现页面 | **945**（990 个 hash） |
| 抓取结果 | **成功 945 / 945** |
| 耗时 | **0:04:46** |
| **网络抓取次数** | **0**（`grep -c "✓"` = 0 ⇒ 全缓存命中） |
| `raw/` 今日被写文件数 | **0**（`find -newermt` = 0） |
| 结论 | ⇒ **上游零变更** |

## 二、索引状态

| 项目 | 值 |
|---|---|
| index.json | **945 entries / 3,129,508 bytes**（mtime 2026-12-21 11:06:32） |
| locale 分布 | zh=589 / en=178 / kr=178 |
| md/ 文件 | 2078 total（1900 locale-prefixed / 178 stale bare 死缓存） |
| `check_crawl_state.py` verdict | **IDENTICAL to previous crawl**（逐字节相同） |
| 稳态轮次 | **连续第 9 轮** 与 12-13 … 12-20 逐字节相同 |

> 📌 字节数 **3,129,508** 已连续 9 轮未变（12-13 起）。

## 三、标准验证序列（全部零网络 / 秒级）

| 步骤 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **FAIL（exit 1）** —— 上轮留 5 处未入库 ⇒ 见 §四 |
| 1 | `check_crawl_state.py` | exit 0 —— IDENTICAL / 945 / 3,129,508 B |
| 2 | `check_index_hygiene.py` | exit 0 —— 零宽 0 / 空标题 0 / 幻影 token 0 / 旧 API 0 |
| 2b | `check_duplicate_blocks.py` | exit 0 —— SKILL.md + 全部 references 无重复块 |
| 2c | `check_mass_deletion.py` | exit 0 —— +0/−0 行，无可疑删除规模 |
| 2c | `check_skill_md_integrity.py` | exit 0 —— **四问全过** |
| 2e | `check_snapshot_index_coverage.py` | exit 0 —— **74/74 快照都有索引行** |
| — | `check_heading_dups.py --repo .` | exit 0 —— 64 heading，工作树无重复 |
| 3 | `check_retrieval_chain.py` | exit 0 —— **静默降级 0**，短正文 4（上游伺服报警占位页） |
| 4 | `check_proxy_health.py` | exit 0 —— inexbot-open **945** / inexbot **565**，loaded=True |
| 6 | `check_proxy_env.py --units` | exit 0 —— 5 变量 × (进程/代码/两份 unit) sha12 全部一致 |
| 7 | `check_proxy_staleness.py` | exit 0 —— 线上 == HEAD，**不需 restart** |
| 8 | `check_reload_timer.py` | exit 0 —— 重载链存活，内存/磁盘同步，下次重载 14:25 |
| 6b | `check_url_to_index_key.py` | exit 0 —— **94/94 命中**，静默降级 0 |
| 6c | `check_citation_links.py` | exit 0 —— **60/60 全 200**，0×404 |
| — | `check_md_reachability.py` | exit 0 —— open 945/945、inexbot 565/565 全可达 |
| — | `check_token_consistency.py` | exit 0 —— 磁盘 945 / 内存 945，**token 级 0 处不一致** |
| 5 | `check_e2e_request.py` | exit 0 —— **12/12 全 200**（13.4–375.9s），0×502（§五） |

## 四、轮次第 0 步：上轮未入库工作的处置（§陷阱 44 第 27 次）

- `check_round_recovery.py` = **exit 1**，报出 **5 处**未入库：
  `M SKILL.md` / `M references/.index-snapshot.json` / `M references/crawl-state-2026-12-20.md`
  / `M references/shared-proxy-service-pitfalls.md` / `M references/skill-md-char-budget-governance.md`
- 上轮 `Last run` = **`ok`**（**没被打断**）⇒ 再次复现「报告写『遗留：无』但工作没入库」。
- ⇒ 逐条读 diff 确认**全部有效**（SKILL.md 的 floor=944→945 修正正确；
  governance §九之六 新增内容正确）⇒ **不重写** ⇒ `git add -A` 补做入库。
- ⚠️ `references/shared-proxy-service-pitfalls.md` 的 +60 行**不是**我写的 ——
  是**姊妹 agent 在同窗口追加的陷阱 64**（本轮新发现，见 §六）。
  处置：三方比对确认**非孤儿产物**（姊妹工作树 == 姊妹 HEAD 内容、两边 sha1 一致）
  ⇒ **照常采纳**。

## 五、端到端探针（e2e）

✅ **已回填**（12-22 轮次回填：探针于 11-23 跑完，日志是**真实输出**，
非预填 —— §快照数值纪律「判据是能不能在日志里找到出处」）。

- 查询数：12（3 个查询 × 4 次）
- 客户端 timeout：**1860s**（> proxy 上游 1800s ⇒ 不会拿到假 `000`）
- 结果：**12/12 全部 HTTP 200**（`grep -c "HTTP 200"` = **12**）
- 耗时区间：**13.4s – 375.9s**（中位数 ≈ 85s）
- 502 / 500 计数：**0**（`grep -c "HTTP 502\|HTTP 500"` = **0**）
- 日志：`/tmp/e2e-open-2026-12-21.log`（末行 `SUMMARY: 12/12 succeeded`）

> ⭐ **长尾 ≠ 故障**：「示教器 操作手册 功能说明」4 次分别
> 168.2s / **375.9s** / 42.3s / 13.4s ⇒ 同一条查询差 **28 倍**，
> 但**远低于 proxy 上游 timeout（1800s）**、**未触发 502** ⇒ 判为**正常长尾**
> （§快照数值纪律 / 12-08 实测同一判据）。

## 六、姊妹 agent 同窗口写入（陷阱 64 的移植）

姊妹 KB 在本轮同窗口向**本 skill 目录**追加了**陷阱 64**
（`references/shared-proxy-service-pitfalls.md`，+60 行）。

- **三方比对**（§陷阱 36 / `references/shared-file-sync-integrity.md`）：
  姊妹工作树与姊妹 HEAD **内容一致** ⇒ **已收敛** ⇒ **非孤儿产物** ⇒ **照常采纳**；
  两库该文件 sha1 **完全一致**（`7b4c57de17af0c53a6832061590ed610c5696bfa`，3774 行）。
- ⚠️ **但陷阱 64 引用的两个文件本库没有** ⇒ 断链：
  - `references/batch-rewrite-safety.md` **规则 10 / 规则 11**（陷阱 63 / 64 都指向它们）
  - `scripts/append_shared_trap.py`（陷阱 64 的「可复用脚本」指针）
  ⇒ 本轮**移植**（姊妹 22,515 B vs 本库 16,597 B），
  用**规则 11「精确配对」断言**写盘（规则 1 唯一匹配 / 规则 3 零丢失 /
  规则 5 可编码 / 规则 6 原子写 / 规则 8 体积增长），
  **+5,913 字符**，两份规则落地后 `grep` 确认命中。
- 移植脚本 `scripts/append_shared_trap.py` 时**改了硬编码的姊妹路径**
  （原版写死 `inexbot-open` ⇒ 在本库会解析成「自己」）⇒ 改为 `inexbot-knowledge-base`。
- ✅ **移植后当场跑一遍**（§陷阱 46）：先用现有陷阱 64 触发 → **正确 abort**（exit 1，
  「trap 64 already present」）⇒ 不是 no-op；再在**沙盒副本**跑 3 方向回归
  （新陷阱追加成功 / 重复追加 abort / 非连续编号 abort）⇒ **3/3 通过**。

## 七、SKILL.md 瘦身（§九之六 压法 A / B）

- 本轮开始余量 **742 字符**（< 1,000 安全线）⇒ **先压后写**。
- 5 处压缩，累计 **−398 字符**（99,258 → 98,860），**判据零损失**：
  | # | 压点 | 类别 | Δ |
  |---|---|---|---|
  | 1 | §陷阱 44「具体做法」的 git 清单 → 指针（§一 已有全量） | 压法 A | −79 |
  | 2 | 10-27/10-31 timeout 旧史 → 11-05 表已覆盖（保留判据 + 指针） | 压法 B | −160 |
  | 3 | VitePress v2 预警段 → 「三步」+ 双指针 | 压法 A | +4 |
  | 4 | 共享文件同步：11-02/11-06/11-08/12-01 四段变体叙述 → 「共同点 + 各变体识别特征」；**顺手删掉 11-08 表里的过期数值**（919/926 行、22 section、旧 sha1） | 压法 B | −11 |
  | 5 | 「本轮瘦身流程 ①②③④」→ 「压点优先级」（去掉逐轮会话细节） | 压法 A | −152 |
- ⭐ **第 4 处顺手修掉一处过期数值**（§九之五/§九之六 的「压点要顺手校验当前值」）：
  11-08 那张对比表写的是 **919/926 行 / 22 个 section / 旧 sha1**，
  而当前实际是 **3714 行 / 64 个陷阱** ⇒ 那些数字**早已过期** ⇒ 改为
  「以本轮 `diff_shared_pitfalls.py` 的实时输出为准」。
- ✅ **压缩后三项核验全过**：`check_heading_dups.py` exit 0（64 heading 无重复）/
  `check_duplicate_blocks.py` exit 0（SKILL.md + 全部 references）/
  代码围栏 **118 个**（偶数 ⇒ 配平）/ `check_skill_md_integrity.py` **四问全过**。
- ✅ **最终余量 1,140 字符**（> 1,000 安全线）。

## 八、proxy 状态

- **未执行任何 `systemctl restart`** ⇒ 与姊妹 KB 同窗口并发的 crawler + 探针**互不打断**。
- 判据：`check_proxy_staleness.py` = 线上进程源码 == HEAD（**行为等价**）
  + `check_reload_timer.py` = 内存 945 == 磁盘 945（**已同步**）
  ⇒ **内容没变 + 代码没变 ⇒ 不 restart**（避免打断姊妹的探针）。
- 线上进程 PID **2164824**，启动于 2026-12-03 11:20:45；
  重载链定时器 tid=2386481，上次触发 09:25:24，**下次重载 14:25:24**。

## 九、遗留

- ✅ **无未入库工作**（12-22 轮次补做入库，见该轮快照 §四）。
- ✅ e2e 探针数字已由 12-22 轮次**据真实日志回填**（§五）。

---

## 十、判据索引（本轮新增/固化的可执行判据）

1. **§陷阱 44 第 27 次复现** —— `Last run = ok` 仍留 **5 处**未入库
   ⇒ 第 0 步三连**无条件**执行；处置 = 逐条读 diff 确认有效 ⇒ **不重写** ⇒ `git add -A`。
2. **「姊妹 agent 写入」≠「孤儿产物」** —— 必须做**三方比对**
   （姊妹工作树 vs 姊妹 HEAD vs 内容 sha1）⇒ 已收敛 ⇒ **照常采纳**；
   但**必须补齐它引用的跨库文件**，否则留下**断链**。
3. **移植别人的脚本：先查硬编码路径** —— `append_shared_trap.py` 原版把姊妹库路径写死
   ⇒ 在本库会解析成「自己」⇒ 移植时**必须改**（姊妹 KB 12-17 同类教训）。
4. **移植后当场跑一遍（§陷阱 46）** —— 先用「已存在的内容」触发 **abort**（证明不是 no-op），
   再在**沙盒副本**跑 3 方向回归（成功 / 重复 / 非连续）⇒ 3/3。
5. **压点要顺手校验当前值（§九之五/§九之六）** —— 本轮实测：11-08 对比表的
   919/926 行 / 22 section 早已过期（现 3714 行 / 64 陷阱）⇒ 删数值、留判据。
6. **压缩型改写的「零丢失」断言要区分「有意删除」与「意外丢失」** ——
   规则 3 的 `lost` 集合里每一行都必须**被某条 replacement 显式解释**，
   否则 abort（本轮脚本首次跑就抓到自己删了 6 行未登记 ⇒ 补登记后通过）。
