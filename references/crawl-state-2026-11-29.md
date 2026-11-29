# 爬取快照：2026-11-29

## 一、爬取结果

| 项 | 值 |
|---|---|
| 爬取 | **944 / 944 成功**，失败 0，耗时 **5m57.3s** |
| 页面总数 | **944**（与 11-28 **持平**，连续第 **3** 天） |
| 网络抓取次数 | **0**（日志 `✓` 行数 = 0）⇒ **全缓存命中，上游零变更** |
| index.json | **3,123,265 bytes**（与 11-28 / 11-27 **逐字节相同**） |
| locale 分布 | zh=**588** / en=**178** / kr=**178**（三者均与 11-28 相同） |
| md / raw 今日改动 | **0 / 0**；`.tmp` 残留 **0** |
| crawl_state verdict | **IDENTICAL**（内容逐字节未变）⇒ 真稳态 |
| 姊妹 KB `inexbot` | **562**（持平） |

> 💡 **耗时 5m57.3s**：与 11-28 的 5m17.3s 同档，比近几轮全缓存命中的 ~3m20s 慢
> ⇒ 原因是本轮与**姊妹 KB 的 crawler + e2e 探针同窗口并发**争 CPU/网络
> （实测 `ps` 看到姊妹 crawler PID 2113097 与姊妹 e2e 探针同时在跑）。
> 仍在 §「并发争 CPU」记录的 1.0–1.8x 区间内，**属正常**，无需处置。

> ⭐ **944 已连续第 3 天逐字节相同**（11-27 首次涨到 944 后，11-28 / 11-29 均为 IDENTICAL）
> ⇒ 上游 11-27 那次 `05.JSON-协议` 目录重构之后**已完全稳定**，
> 旧 `04.dev-rt` 路径的 152 个 md/raw 仍是**不可达死缓存**（不在 index，无副作用）。

## 二、⭐ 本轮最重要的动作：回收上一轮（11-28）的未入库工作

**背景**：11-28 那轮 `Last run` = **`ok`**（**没被打断**）——
按 §陷阱 44 的规则，**没被打断也不代表工作入库了** ⇒ 本轮第 0 步独立核验。

`git status -sb` 实测发现 **3 处未入库**：

```
 M SKILL.md                                        ← 11-28 轮末新增的 §陷阱 44 补充段
?? references/cron-round-recovery-playbook.md      ← 11-28 新增物：轮次恢复手册（153 行）
?? scripts/check_round_recovery.py                ← 11-28 新增物：第 0 步核验脚本（133 行）
```

⇒ 🔴 **§陷阱 44 在本库第 8 次复现**（11-21 的 5 处 / 11-22 的 2 处 / 11-23 的 4 处 /
11-24 的 2 处 / 11-25 的 7 处 / 11-26 的 1 处 / 11-27 的 6 处 / **11-28 的 3 处**）。
⇒ **11-28 的 `Last run` 是 `ok`** ⇒ 再次印证「**没有被打断 ≠ 工作已入库**」，
**任何外部信号都不会提示你要去查** ⇒ 第 0 步的三连核验必须**无条件执行**。

### 补做内容：**不重写，只修半截 + 入库**

按 `references/cron-round-recovery-playbook.md` §三 的判读顺序
（先看 `git status` → 内容有效则补做入库，**不重写**）：

| 产物 | 核验结论 | 本轮动作 |
|---|---|---|
| `references/cron-round-recovery-playbook.md` | **内容完整**（153 行，六节齐全：核心判据 / 被打断≠没入库 / 根因机制 / 收尾清单 / push 通道 / 实操记录） | **直接入库**（未重写） |
| `scripts/check_round_recovery.py` | **已实跑验证**（本轮第 0 步首次运行 ⇒ 正确报 exit 1 + 列出 3 处脏条目） | **直接入库** |
| `SKILL.md` | ⚠️ **含一处「半截行」编辑事故**（见下） | **修好半截再入库** |

### ⚠️ 发现并修复了一处「半截行」编辑事故（`references/cron-completion-discipline.md`）

`git diff SKILL.md` 里 11-28 轮末的编辑把**两个段落粘成了一行**：

```
- ... 11-25 的 7 处 / 11-26 的 1 处 / **11-27 的 6 处**）。> **11-26 那轮尤其值得记**：它的 ...
+ ... 11-25 的 7 处 / 11-26 的 1 处 / **11-27 的 6 处**）。
+ > **11-26 那轮尤其值得记**：它的 ...
```

⇒ **`git diff --stat` 只显示「1 -」，看着像正常精简**（正是文档里记录的那条判据）。
⇒ 本轮 `patch` 修复为两行独立段落（SKILL.md 第 1986 行附近），
**并把 §陷阱 41 的字符数重新核过**（见 §五）。

### 入库结果

- commit `0493162` — `docs(recovery): add round-0 recovery playbook + verifier script, fix half-line edit in SKILL.md`
- ⚠️ **HTTPS push 失败**：`Failed to connect to github.com port 443 after 130310 ms`
  ⇒ 而 `check_git_channel.py` 的 :443 探针 **3/3 OK** ⇒ **又一次「假绿」**（§陷阱 30）
  ⇒ **按既定判据直接切 SSH 传输通道**（一次性语法，不改 remote 配置）：
  `git push git@github.com:inexbot/inexbot-open-knowledge-base.git main:main`
  ⇒ **一次成功**（`b843df0..0493162`）
- ⚠️ **顺带补推了 11-28 遗留的 3 个未推 commit**（`81e45f0` / `cff10ed` / `b843df0`）
  —— 本轮开跑时仓库状态是 `ahead 3`（**commit 在本地但没上远端**）。
  ⇒ **`push` 失败 ≠ 工作没入库**（§陷阱 4 的同族坑）⇒ 用 `merge-base --is-ancestor` 判定。
- 远端核验：`git fetch <ssh-url> main:refs/remotes/sshcheck/main`
  → `merge-base --is-ancestor 0493162 refs/remotes/sshcheck/main` = **YES** ⇒ `IN remote`
- ⚠️ **顺带修了一个追踪引用假象**：SSH push **不更新 `origin/main`** ⇒ `git status -sb`
  仍显示 `ahead 4`（**假象**）⇒ `git update-ref refs/remotes/origin/main 0493162` 后
  才显示 `## main...origin/main`（干净）。**「ahead N」要配合 `merge-base` 判读，别直接当未推送。**

## 三、标准验证序列（全绿）

| 步骤 | 结果 |
|---|---|
| 0) `check_round_recovery.py` | exit 1（**发现 3 处未入库**）→ 本轮补齐 → 现 exit 0 |
| 1) `check_crawl_state.py` | **IDENTICAL**，944 条 / 3,123,265 bytes / zh=588 en=178 kr=178 |
| 2) `check_index_hygiene.py` | 零宽 **0** / 空标题 **0** / 空 snippet **34**（上游空目录页）/ 幻影 token 可达 **0** / 旧 API 可达 **0** |
| 3) `check_retrieval_chain.py` | **静默降级(==800) = 0**；短正文 4 条（伺服报警占位页 61–71 B，上游本来就短）；异常 False |
| 4) `check_proxy_health.py` | open **944** / 姊妹 **562**，均 `loaded=True`（floor/target 判据；**本轮 FLOOR 已从 832 上调到 944**） |
| 5) `check_e2e_request.py` | **12/12 全 200**，耗时 37.9–101.2s，**无一触到 300s 边界** |
| 6) `check_proxy_env.py --units` | 5 个变量三处 sha12 逐项一致（`HERMES_TIMEOUT` = 1800 ✅） |
| 7) `check_proxy_staleness.py` | 线上 PID **2016323** 源码 == HEAD `b9def11` → **NOT stale，无需 restart** |
| 8) `check_reload_timer.py` | 重载链存活；**内存 944 == 磁盘 944** → 已重载；下次 **15:07:04**（在 239 分钟后） |
| 6b) `check_url_to_index_key.py` | **94/94** 命中；静默降级 0；no-md lookup 0 |
| 6c) `check_citation_links.py` | **60/60 全 200**，404 = **0** ⇒ 11-27 上游改名的引用链接**已自愈** |
| md 可达性 | 本库 **944/944**、姊妹 **562/562** |
| token 级一致性 | **PASS**（两库各 0 处不一致） |

## 四、共享文件同步

- 姊妹 KB 的 `shared-proxy-service-pitfalls.md` 新增了 **陷阱 50**
  （「姊妹 KB 的 `verify_kb.py` 失败 —— 「重建中间态」还是「目录改名留下的死缓存」？」，77 行）。
- `diff_shared_pitfalls.py` 实测：**仅 1 个 hunk**（`@@ -2720,78 +2720 @@`），
  姊妹**纯追加**、**未删我们任何一行** ⇒ 属「姊妹严格超集」⇒ **直接 cp 覆盖**（不用跑合并脚本）。
- 同步后两库 sha1 归一：`a6a81f73058247505246b5c9f67c39ae982415f7`（2797 行 / 50 sections）。
- `check_shared_pitfalls_structure.py` → **OK**（无重复/孤儿/截断/交错）；
  `test_shared_pitfalls_structure.py` → **exit 0**（完好样本 exit 0 + 损坏样本 exit 1 两条都验过）。

## 五、⭐ FLOOR 从 832 上调到 944（判据收紧）+ 顺带修掉一个「陈旧 fixture」

**依据**（`references/proxy-health-baseline-semantics.md`）：FLOOR 的语义是
「**上一个 known-good 索引的 docs 数**」⇒ KB 稳定增长后应跟着抬，
否则**回归信号被静默削弱**。

**抬的前提（本轮两条都满足）**：

1. 磁盘 index **连续 3 轮逐字节相同**（11-27 / 11-28 / 11-29 全 IDENTICAL）；
2. **proxy 内存 == 磁盘**（944 == 944）⇒ 不是重载窗口，是真稳态。

⇒ 抬完之后，**「掉到 944 以下」才算回归**；此前停在 832 时，
**832–944 之间的任何下降（例如 sidebar 部分抽取失败掉到 900）都不会被报出来**。

### ⚠️ 抬完立刻暴露了一个「陈旧 fixture」

`scripts/test_proxy_health_regression.py` 的 payload 里**硬编码了 832**
⇒ FLOOR 一抬到 944，第 1 个用例（memory=832）就变成
「memory < floor 且 < disk」= **真回归**（exit 1），而用例仍期望 exit 0
⇒ **测试报 FAIL**。

⇒ ⚠️ **那个 FAIL 是「测试陈旧」而不是「检查器坏了」** —— 但它恰恰是这个测试文件
存在的意义：**fixture 钉在魔法数字上，就会悄悄不再测它本来要测的不变量**。
⇒ **已修**：测试改为**从 `cph.BASELINES` 推导 fixture**
（`FLOOR` / `DISK = FLOOR + 50` / `REGRESS = FLOOR - 50`）
⇒ **对 FLOOR 变化免疫**，重跑 **5/5 全通过**。

> 💡 **通则**：**测试 fixture 应当测「关系」而不是「数字」。**
> 一旦 fixture 里出现裸的 `832` / `944`，它就会在某次基线调整时变成假警报。

## 六、§陷阱 41 瘦身核对

- SKILL.md 开跑时 **96,334 字符 / 155,781 字节 / 2,414 行**（距 100,000 上限剩 **3,666**）。
- 本轮把「最新一轮要点」换成 11-29 的精简版（历史正文留在 `references/`）。
- 规则/判据/陷阱一律留在 SKILL.md；只有「某一轮跑成了什么样」属于会话细节 ⇒ 放 references/。

## 七、遗留与观察

1. **§陷阱 44 第 8 次复现**（11-28 的 3 处，`Last run = ok`）⇒ 本轮已补齐入库。
   ⇒ **「没有被打断」不是不查的理由** —— 判据仍是 `git status`，且必须**无条件**执行。
2. **github :443 又假绿**：探针 3/3 OK 但真实 push 超时 130s ⇒ 切 SSH 一次成功。
   ⇒ 印证 §陷阱 30「探针绿 ≠ push 能成」⇒ **判据必须是「push 失败后立即复探；失败即切 SSH」**。
3. **本轮全程零 proxy restart**：内容维度（**内存 944 == 磁盘 944**，已重载）
   + 代码维度（staleness 行为等价）⇒ 不需要 restart（同 11-18 先例）；
   且**未打断姊妹 KB 的探针**（姊妹 e2e 探针 PID 2113097 全程在飞，本轮全程未 restart proxy）。
4. **e2e 探针按「编排铁律」在轮次最开始起跑**（不是序列第 5 步）⇒ 12/12 全部跑完，
   未撞工具调用上限（11-11 姊妹 KB 那轮只拿到 10/12）。
5. **探针日志文件名带 KB 后缀**（本库 `/tmp/e2e-open-20261129.log`，
   姊妹 `/tmp/e2e-inexbot-*.log`）⇒ 本轮无互相覆盖。
6. journal 按进程切片（PID 2016323）：`Unknown key` **0** / HTTP 500 **0** / HTTP 502 **0** /
   `RELOAD FAILED` **0** / `Traceback` **0**；HTTP 200 = **314** / 404 = **142**
   （**全是外部扫描器**，如 `/nice%20ports,/Trinity.txt.bak`）。
7. 旧 `04.dev-rt` 死缓存仍留在 `md/`+`raw/`（各 152 个）⇒ **不可达、无副作用，保留不清理**
   （清理需 `unlink()`，且死缓存对用户回答无影响）。
