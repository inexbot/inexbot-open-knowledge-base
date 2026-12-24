# 2026-12-24 爬取快照 — `inexbot-open`（开放平台知识库）

> **轮次结论**：**945** 稳态，**连续第 12 轮**逐字节相同（3,129,508 bytes，
> sha256_12 `d8cd1a9a9e86`）⇒ **上游零变更**。标准验证序列**全绿**，
> e2e **12/12 全 200**（72.4–195.9s，**0×502/500/000**），全程**零 proxy restart**。

---

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取起止 | 11:00:48 → 11:05:43 |
| 耗时 | **4:54.9**（0 抓取，常态区间 4:39–5:07） |
| 页面发现 | 945 个页面 / 990 个 hash |
| 成功 | **945 / 945** |
| index.json | **3,129,508 bytes**，sha256_12 `d8cd1a9a9e86` |
| locale | zh=589 / en=178 / kr=178 |
| md/ | 2078 个文件（1900 带 locale 前缀 + 178 个无前缀死缓存） |

### 上游零变更的三重判据（全部成立）

1. **docs 数 + 字节数双持平** —— `check_crawl_state.py` 判定
   `IDENTICAL to previous crawl (content byte-for-byte unchanged)`
   （previous: 945 docs, 3,129,508 bytes, 2026-12-23 11:06:18）；
2. **日志 `✓` 计数 = 0** ⇒ 零网络请求 ⇒ 全缓存命中 ⇒ 上游不可能动过；
3. **`raw/` 最新 mtime 停在 2026-12-11 11:01**（不是今天）⇒ **本轮 raw 重写 0**。

⇒ sha256_12 `d8cd1a9a9e86` 与 12-13 … 12-23 **逐字节相同**，**连续第 12 轮**。

---

## 二、轮次第 0 步（上轮收尾核验，§陷阱 44）

🔴 **§陷阱 44 第 29 次复现** —— 上一轮 `Last run` = **`ok`（根本没被打断）**，
仍留 **5 处未入库**（4 个 `M` + 1 个未跟踪 `??`）：

```
 M SKILL.md
 M references/batch-rewrite-safety.md
 M references/cron-completion-discipline.md
 M references/skill-md-char-budget-governance.md
 M scripts/check_shared_pitfalls_structure.py
?? scripts/check_shared_file_sync.py
```

⇒ **逐条读 diff 判定内容全部有效**（新增的是文档规则 11b/11c、patch 截断事故的
复盘、以及一个共享文件同步探针）⇒ **不重写** ⇒ 本轮 `git add -A` 补做入库。
⇒ ⚠️ 根因仍是「**新增物排在 commit 之后**」⇒ 「最后一步 = commit + push」。

---

## 三、本轮新增/修正

### 3.1 ⭐⭐ `check_shared_file_sync.py` —— 修掉一个「恒红」守卫（假红）

上轮新写的共享文件同步探针首版判据是「**sha12 不等 ⇒ FAIL**」，
本轮**首次实跑就恒红**：`batch-rewrite-safety.md` 两库 sha12 不同 ⇒ FAIL。

**真相**：两库该文件**只差 1 行** —— 是「视角措辞」：

```
< > `inexbot-open-knowledge-base/references/batch-rewrite-safety.md` **内容同步**（改一份要同步另一份）。
---
> > `inexbot-knowledge-base/references/batch-rewrite-safety.md` **内容同步**（改一份要同步另一份）。
```

⇒ 姊妹写「姊妹 KB（`inexbot`）」、本库写「姊妹 KB（`inexbot-open`）」
⇒ **§陷阱 49 的已知形态** ⇒ **不算漂移**。
⚠️ **一个恒红的守卫比没有守卫更糟**（§陷阱 47 的镜像）⇒ 真故障会被淹没。

**修复**：先把两份里的**库名 token 归一化**再比 ⇒ 三态判据：

| 归一化后 | 判定 | 输出 |
|---|---|---|
| 逐字节相同 | 一致 | `[OK]` |
| 仅差库名 token | **视角措辞，不是漂移** | `[OK] (perspective-wording only, NOT drift)` |
| 仍不等 | **真漂移** | `[FAIL] (REAL drift)` + 归一化后的 diff 摘要 |

⚠️ **归一化 token 必须按长度降序排列** —— Python `re` 的交替是「最左优先」，
否则短 token（`inexbot`）会先吃掉长 token（`inexbot-open`）的前缀
⇒ 归一化失效 ⇒ 视角差异仍被判成漂移。
**本轮就是先写错、后被回归测试抓出来的**（见 3.2）。

### 3.2 ⭐⭐ 新增回归测试 `test_shared_file_sync_regression.py`（5 方向）

按 `references/guard-script-verification.md`「跑过一次 ≠ 验证过」：
守卫必须证明**能 FAIL**（否则假绿），也必须证明**不恒红**。

| # | 样本 | 期望 | 作用 |
|---|---|---|---|
| 1 | 完好（逐字节相同） | exit 0 | 不误报 |
| 2 | **视角措辞差异**（只差库名） | exit 0 | §陷阱 49 不算漂移 |
| 3 | **真漂移（缺一整段）** | exit 1 | 能真的抓到（12-23 现场形态） |
| 4 | 真漂移（内容不同） | exit 1 | 能真的抓到 |
| 5 | 姊妹侧文件缺失 | exit 1 | 能真的抓到 |

⇒ **首跑 `REGRESSION_FAIL 1/5`**（case 2 假红）⇒ 修正归一化 token 排序
⇒ **重跑 `REGRESSION_OK 5/5`** ✅。
⭐ **元教训：回归测试当场抓出了我自己的 bug** —— 若只跑「真实目标」，
这个恒红守卫会带着「永远 FAIL」的假象入库，且**看起来一切正常**。

### 3.3 ⭐ 字符预算第 12 次治理

开局 **99,199 字符 / 余量 801**（**低于 1,000 安全线**）⇒ 先瘦身再写入。
压法 ④（**详情已在 `references/` 里、SKILL.md 只是复述** ⇒ 零信息损失）：
把「压点时校验当前值」的**四种形态**从 12 行散文压成 6 行清单
⇒ **−385 字符** ⇒ **98,814 / 余量 1,186** ✅（压前已断言四种形态的判据
仍在 `references/skill-md-char-budget-governance.md` §九之五 / §九之六里）。

---

## 四、标准验证序列（全绿）

| # | 检查 | 结果 |
|---|---|---|
| 1 | `check_crawl_state.py` | **IDENTICAL**（945 docs / 3,129,508 bytes）✅ |
| 2 | `check_index_hygiene.py` | 零宽 **0** / 空标题 **0** / 幻影 token 可达 **0** / 旧 API 可达 **0** / 空 snippet **34**（上游空目录页）✅ |
| 2b | `check_duplicate_blocks.py` | 全部文件 **OK** ✅ |
| 2c | `check_mass_deletion.py` + `check_skill_md_integrity.py` | **+0/-0 PASS** / 四问全过 ✅ |
| 3 | `check_retrieval_chain.py` | 静默降级（==800）**0**；短正文 **4**（= 姊妹库 4 个一行伺服报警占位页）✅ |
| 4 | `check_proxy_health.py` | `inexbot-open` 945（floor 945）/ `inexbot` 565（floor 562），均 `loaded=True` ✅ |
| 5 | `check_e2e_request.py` | **12/12 全 200**（72.4–195.9s，0×502/500/000；最慢 195.9s **远低于**上游 1800s ⇒ **正常长尾**）✅ |
| 6 | `check_citation_links.py` | **60/60 全 200**（cjk pool 587），0×404 / 0 网络错 ✅ |
| 6e | `check_snapshot_index_coverage.py` | **78/78** 全覆盖 ✅ |
| 7 | `check_heading_dups.py` | SKILL.md **new: 0**；`cron-completion-discipline.md` **new: 5**（合法新增）✅ |
| 8 | `check_reload_timer.py` | **exit 0** —— 内存 945 == 磁盘 945 **已同步**；下次重载 **12:26:08** ✅ |
| — | `check_shared_file_sync.py`（本轮新） | **exit 0** —— 两库共享文件一致（batch-rewrite-safety 仅差视角措辞）✅ |
| — | `check_shared_file_sync_regression.py`（本轮新） | **REGRESSION_OK 5/5** ✅ |

⭐ **全程零 proxy restart** —— 判据 1（爬前内存已是新值）+ 判据 2（代码未改）
⇒ 重启收益为零、风险为正（会打断姊妹库同窗口的 e2e 探针）。

---

## 五、并发情况

姊妹库（`inexbot`）本轮同窗口并发：其 crawler 已于本轮开始前完成、
其 e2e 探针于 **11:05 左右**启动 ⇒ 与本库探针有重叠窗口。
⇒ 两库日志文件名**带 KB 名后缀**（`/tmp/e2e-open-2026-12-24.log` vs
`/tmp/e2e-2026-12-24.log`）⇒ **不互相覆盖**。
⇒ 本轮**未 restart proxy** ⇒ 未打断对方探针。

---

## 六、遗留

- 无（姊妹库 `references/batch-rewrite-safety.md` 与本库**仅差 1 行视角措辞**
  ⇒ 按 §陷阱 49 **不 cp**，保持等价）。
