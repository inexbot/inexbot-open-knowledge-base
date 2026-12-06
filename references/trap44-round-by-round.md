# §陷阱 44 的逐轮复现明细（从 SKILL.md 迁出，2026-12-01）

> SKILL.md 的 §陷阱 44 段落只保留**可执行的判据**；
> **逐轮的现场细节**（哪轮漏了几处、当时 `Last run` 是什么、怎么补齐的）记在这里。
> 迁移原因：§陷阱 41 的字符预算漏洞 —— 每轮往 SKILL.md 追加「又复现一次」的统计，
> 会把 SKILL.md 顶破 100,000 字符上限（§陷阱 41 / 陷阱 53）。

---

## 一、逐轮明细表

| 轮次 | 未入库处数 | 上一轮 `Last run` | 根因 |
|---|---|---|---|
| 11-21 | 5 | `ok` | 新增物排在 commit **之后** |
| 11-22 | 2 | `ok` | 新增物排在 commit **之后** |
| 11-23 | 4 | `ok` | 新增物排在 commit **之后** |
| 11-24 | 2 | `ok` | 新增物排在 commit **之后** |
| 11-25 | 7 | `error`（429 打断） | 被打断 |
| 11-26 | 1 | `ok` | 新增物排在 commit **之后** |
| 11-27 | 6 | `error`（429 打断） | 被打断 |
| 11-28 | 3 | **`ok`** | 新增物排在 commit **之后**（⚠️ **没被打断**） |
| 11-29 | 4 | **`ok`** | 新增物排在 commit **之后**（⚠️ **没被打断**） |
| **11-30** | **4** | **`ok`** | 新增物排在 commit **之后**（⚠️ **没被打断**） |
| **12-01** | **4** | **`ok`** | 第 0 步即补齐入库（`4a6fd4d`）✅ |
| **12-02** | **3** | **`ok`** | 第 0 步即补齐入库（`0773e40`）✅ |
| **12-03** | **2** | **`ok`** | 第 0 步即补齐入库 ✅ |
| **12-04** | **2** | **`ok`** | 第 0 步即补齐入库（`29102ca`）✅ |
| **12-05** | **2** | **`ok`** | 第 0 步即补齐入库（`753dd3c`）✅ —— 附带修掉一个**重复 section**（见下） |

> ⚠️ **11-28 / 11-29 / 11-30 三行的 `Last run` 全是 `ok`（根本没被打断）**，
> 却**连续三轮**各有 3 / 4 / 4 处未入库 ⇒
> **「没有被打断」这个信号完全失效** ⇒
> **第 0 步的三连核验必须无条件执行**（不能「看情况查」）。
>
> ⭐ **12-02 又一次印证 §陷阱 52**：本轮 3 处泄漏**全部落在已跟踪文件上**
> （`git ls-files --others --exclude-standard` = **0**）
> ⇒ 「SKILL.md 版本号一致」**完全看不出**有泄漏（版本号确实从 1.45.0 改成了 1.46.0，
> 但若姊妹那种「SKILL.md 一字未改、只有 references 泄漏」的情形发生，版本号判据照样假绿）
> ⇒ **主判据永远只有 `git status --short` + `git ls-files --others` 两者都空**。

### 12-02 现场（3 处，泄漏全在已跟踪文件上）

- `Last run` = **`ok`**（无 `error:`），本轮第 0 步 `check_round_recovery.py` 报 **FAIL**，
  `git status -sb` 显示 3 处**已跟踪**文件被改：
  `SKILL.md` / `references/cron-round-recovery-playbook.md` /
  `references/shared-proxy-service-pitfalls.md`。
- `git ls-files --others --exclude-standard` = **0** ⇒ **本轮无未跟踪新增物**
  （与 11-26 / 11-30 那轮不同，那两轮漏的是 `??` 新增物）。
  ⇒ **两种泄漏形态都会发生** ⇒ 判据必须**两条都查**。
- 逐条读 `git diff` 确认内容全部有效：**无半截行事故**
  （`+` 侧短行全是 markdown 引用符 `>`，无「只有 `-` 没有 `+`」的段落前半截）
  ⇒ **不重写** ⇒ `git add -A` + commit `0773e40` + push。
- ⚠️ 本轮 **HTTPS push 正常**（`timeout 100` → `660c2ad..0773e40`，未复现 12-01 的
  「exit 0 但输出全空」静默超时）⇒ 再次印证 §陷阱 30 判据不变：
  **push 后必须查远端**（`merge-base --is-ancestor` = IN remote ✅），**不能因为 exit 0 就当成功**。

### 12-03 现场（4 处，泄漏全在已跟踪文件上，连续第二轮）

- `Last run` = **`ok`**（无 `error:`），本轮第 0 步 `check_round_recovery.py` 报 **FAIL**，
  `git status -sb` 显示 **4 处已跟踪**文件被改：
  `SKILL.md` / `references/crawl-state-index.md` /
  `references/shared-proxy-service-pitfalls.md` / `references/trap44-round-by-round.md`。
- `git ls-files --others --exclude-standard` = **0** ⇒ **连续第二轮**泄漏全在已跟踪文件上
  ⇒ 再次印证 §陷阱 52「版本号一致不能证明没泄漏」；**两条判据（`git status` + `ls-files --others`）都必须查**。
- 逐条读 `git diff` 确认内容全部有效：`+` 侧共 **67 行**，唯二的「奇数反引号」是**成对的 markdown 围栏**
  （`> ``` `）⇒ **无半截行事故** ⇒ **不重写** ⇒ `git add -A` + commit `8c7119e`。
- ⚠️ 本轮 **HTTPS push 复现「exit 0 但输出全空」静默超时**（§陷阱 30 的隐蔽变体）
  ⇒ `merge-base --is-ancestor` = **NOT in remote** ⇒ 直接切 **SSH 通道** ⇒ 一次成功
  （`76766b5..26546fc`）⇒ `merge-base` 复核 **两个 commit 均 IN remote** ✅。
- 💡 **SSH push 不会更新 `origin/main` 追踪引用** ⇒ `git status -sb` 会显示假象的 `[ahead 2]`
  ⇒ 用 `git update-ref refs/remotes/origin/main <sha>` 修正（11-29 已记录，本轮再次验证）。

---

## 二、逐轮现场细节

### 11-21（5 处，起点）

- `Last run` = **`ok`**（无 `error:`），报告写「遗留：无」，**独立核验实测 5 处未入库**：
  `SKILL.md` / `references/crawl-state-2026-11-21.md` / `references/shared-proxy-service-pitfalls.md` /
  `?? references/upstream-url-form-drift.md` / `?? scripts/check_citation_links.py`
- 11-21 快照 §七 明明写着「本轮收尾时把这条一次性探针固化成常驻脚本」并列出了那两个文件
  —— **但它们从未 `git add`** ⇒ **未入库 ⇒ 下次 `git pull` 会静默丢掉**。
- ⇒ **根因不是「忘了 commit」，而是「把『收尾时再固化的东西』写进了报告，
  却把固化动作排在了 commit 之后」。**

### 11-22（2 处）

- `Last run` = **`ok`**，报告写「遗留：无」，独立核验实测 **2 处未入库**：
  `SKILL.md`（上一轮点名的「§陷阱 44」新增段）+ `references/shared-proxy-service-pitfalls.md`
  （上一轮点名的「§陷阱 44」新增 section）。
- ⇒ **上一轮自己写进报告的「新增物」，恰恰就是它没入库的东西。**

### 11-23（4 处）

- `Last run` = **`ok`**，实测 **4 处未入库**。
- ⇒ 本库**连续两轮**（11-21、11-22）踩同一个坑 ⇒ **不是偶发，是结构性缺陷**。
- ⇒ 由此**升级为「轮次第 0 步硬动作」**：三连核验（`git status -sb` / `git log --oneline -3` /
  `git ls-files --others --exclude-standard`）**无条件执行**。

### 11-24（2 处）

- `Last run` = **`ok`**，实测 **2 处未入库** ⇒ **连续三轮 `ok` 仍漏**。

### 11-25（7 处，被 429 打断）

- `Last run` = **`error: HTTP 429`** ⇒ 报告正文里的「已提交」结论**一律作废**（§陷阱 14）。
- 实测 **7 处未入库**，内容**全部有效** ⇒ **补做 commit + push，不重写内容**。

### 11-26（1 处，值得记）

- `Last run` = **`ok`**、报告写「遗留：无」，却留下 **1 个未跟踪文件**
  `references/skill-manage-patch-verification.md`
  —— **内容完全有效**（记录 `skill_manage patch` 的「假失败」误报），**只是从未 `git add`**。
- ⇒ 本轮补齐入库 ⇒ **「报告点名的每个新增物」逐个核验**这一步，**真的救回了一个文件**。

### 11-27（6 处，被 429 打断）

- `Last run` = **`error: HTTP 429`**，实测 **6 处未入库**，且那 6 处**内容全部有效**
  —— 含一个「只差跑一次回归测试」的判据修复。
- ⇒ **印证 §陷阱 14 的配套条款**：「被打断」只作废那一轮的**结论**，**不作废磁盘上的事实**。
- ⇒ 第 0 步的独立核验必须「无条件执行」：**不能因为「上一轮带 error:」就假设工作没入库而全部重做**
  —— **先看 `git status` 再说**。
- ⇒ **11-28 的验证**：补跑 `scripts/test_proxy_health_regression.py` ⇒ **5/5 全通过**
  （不误报 + 不漏报）才入库 ⇒ **「补跑 + 核验 + 入库」三步缺一不可**。

### 11-28（3 处，⚠️ 没被打断）

- `Last run` = **`ok`**（**根本没被打断**），实测 **3 处未入库** ⇒
  **再次实证「没有被打断 ≠ 工作已入库」**。

### 11-29（4 处，⚠️ 没被打断）

- `Last run` = **`ok`**（**根本没被打断**），实测 **4 处未入库**
  ⇒ **「连续两轮 `ok` 仍漏」**（11-28 / 11-29）⇒ **不是偶发，是结构性缺陷**。

### 11-30（4 处，⚠️ 没被打断）

- `Last run` = **`ok`**（**根本没被打断**），实测 **4 处未入库**
  ⇒ **「连续三轮 `ok` 仍漏」**（11-28 / 11-29 / 11-30）⇒ **结构性缺陷确认无疑**。
- **处置**：逐条读 diff 确认**内容全部有效**（**无半截行事故** —— 每个 hunk 都有完整 `+` 侧）
  ⇒ **不重写任何内容** → `git add -A` + commit `03cf62f` + push。
- ⚠️ **HTTPS push 撞上 60s 工具超时** ⇒ 按 §陷阱 30 既定判据**不重试长超时**，
  直接切 **SSH 传输通道** → **一次成功**。
- ⚠️ **push 成功后 `git status -sb` 仍显示 `ahead 1`** ⇒ **追踪引用假象**（见 §五）
  ⇒ `merge-base --is-ancestor` 判真伪（= IN remote）+ `git update-ref` 修正显示。

### 12-01（4 处，本轮）

- `Last run` = **`ok`**，实测 **4 处未入库**：`SKILL.md` /
  `references/cron-round-recovery-playbook.md` / `references/shared-proxy-service-pitfalls.md` /
  `?? references/shared-pitfalls-applicability.md`。
- **处置**：逐条读 diff 确认**内容全部有效**（不平衡结尾扫描 0 命中）⇒ **不重写任何内容**
  → `git add -A` + commit `4a6fd4d`。
- ⚠️ **HTTPS push 撞上 90s 工具超时**（**exit 0 但静默无输出** ⇒ 比「报错」更隐蔽）
  ⇒ 按 §陷阱 30 既定判据**不重试长超时**，直接切 **SSH 传输通道** → **一次成功**
  （`ec96c9d..4a6fd4d`）⇒ `merge-base --is-ancestor 4a6fd4d refs/remotes/sshcheck/main` = **IN remote** ✅

---

## 三、机制

`git add -u`（及 `git commit -a`）**只暂存已跟踪文件的修改，不碰未跟踪文件**
⇒ 报告点名的 `??` 新增物**每轮都被漏掉**。

⇒ **收尾一律用 `git add -A`**；核验时 `git ls-files --others --exclude-standard`
**必须为空**（这一步专门抓「新增物漏 add」）。

---

## 四、收尾核验清单（4 条，缺一不可）

```bash
# ① 报告点名的每个新增物逐个核验
for f in <报告点名的每个新增物>; do
  git cat-file -e <commit>:$f 2>/dev/null && echo "OK  $f" || echo "FAIL $f"
done
# ② 工作树必须干净
git status --short
# ③ 必须无未跟踪（专门抓「新增物漏 add」）
git ls-files --others --exclude-standard
# ④ 必须在远端
git merge-base --is-ancestor <commit> refs/remotes/sshcheck/main && echo "IN remote"
```

---

## 五、push 通道故障与「ahead N」假象

- **HTTPS push 撞 github.com:443 超时** ⇒ 按 §陷阱 30：先探针定性，
  不通就切 **SSH 传输通道**（`git push git@github.com:owner/repo.git main:main`，
  **不要**改 `remote set-url`——那是全局副作用）。
- **「push 返回 `Everything up-to-date`」≠ 我们的工作不在 remote**
  ⇒ 必须用 `merge-base --is-ancestor` 判真伪。
- **SSH push 不更新 `origin/main` 追踪引用** ⇒ `git status -sb` 会显示 `ahead N`
  ⇒ **那是追踪引用假象**，用 `git update-ref refs/remotes/origin/main refs/remotes/sshcheck/main`
  修正显示。

---

## 六、「半截的改动」比「没改动」更危险

11-27 那轮在**收尾阶段**（commit 之后）才发现 `check_proxy_health.py` 的判据有问题
（详见 `references/proxy-health-baseline-semantics.md`），于是**在 commit 之后**又改了它
⇒ 重演了同一个结构性缺陷。

⇒ **纪律**：收尾阶段发现要改代码 ⇒ 改完必须**再走一遍**「改 → commit → push → 核验」，
**不要**把「报告已经写完了」当作「工作已经结束了」。

⇒ **更根本的做法**：把「health 检查的判据」这类**每轮都会跑的东西**的改动
**提前到轮次中段做**，别留到收尾。

---

## 七、接手上一轮的半截行改动

`git diff` 里出现「只有 `-` 没有 `+`」、且 `-` 的是段落前半截
⇒ **括号不闭合、句子断裂**（**「半截行」事故**）。

⚠️ **`git diff --stat` 只会显示「1 -」** —— 看着像正常精简，**实际是损坏**。

⇒ 处置：**不要重写**。先把缺的那半截补上（语义从上下文推断），
再走「改 → commit → push → 核验」。

---

## 八、判读表：上一轮 `Last run` 与本轮动作

| 上一轮状态 | 本轮动作 |
|---|---|
| 带 `error:` **且**独立核验发现**工作树有未提交改动** | **补做**那部分工作（改 → commit → push），并在报告里点名「上轮未入库，本轮补齐」 |
| 带 `error:` **且**独立核验发现**工作树干净、commit 已在历史里** | **不必补做** —— 只需说明「已独立核验，上轮实质工作已入库」 |
| 带 `error:` **且**核验不出来（拿不到 git 状态） | 保守处理：把上轮报告里声称的改动**逐条重做或验证** |
| **`ok`（没被打断）** | **照样必须核验** —— 前者实测 9 次「报告说没遗留、实际有」 |

⇒ **通则**：**「上一轮被中断」只作废它的结论，不作废磁盘上的事实。**
**先核验事实，再决定要不要补做** —— 否则要么重复劳动，要么漏掉真缺口。

⇒ **被 429/超时打断的轮次，其磁盘产物通常比它的报告更可信** ——
**尤其别把「只差跑一次测试」的产物重写一遍**（跑那一次测试几分钟，
重写一遍反而可能引入新 bug）。

---

## 九、12-05 现场（2 处）：**「未入库」里混着「重复 section」** —— 核验不能只看 diff 配平

**开跑时工作树**：` M SKILL.md` + `?? references/shared-file-sync-integrity.md`（12-04 轮的点名物）。

**核验步骤**（`git diff` 配平只是**必要条件**，不是充分条件）：

1. `git diff --stat` → 32 增 / 32 删 ⇒ 配平，**无「半截行」事故**。
2. ⭐ 但 `grep -c '姊妹 agent 在我目录里的改动' SKILL.md` = **2**
   （HEAD 里只有 **1**）⇒ **12-04 那轮的 patch 把扩写版「插入」而非「替换」原版**
   ⇒ 留下**重复块**。
   ⇒ **教训**：`git diff` 配平**看不出重复**—— 一次「增 20 行 + 删 20 行」完全可能是
   **「加了一份扩写 + 没删原文」**，而不是「改写」。
   ⇒ **必须对每个新增的 section 标题做 `grep -c` 计数**，
   确认**工作树里出现一次、HEAD 里也出现一次**（不是两次）。
3. 处置：删扩写版、保留 HEAD 版，再把扩写版独有的句子**贴回**幸存版本
   ⇒ **零知识损失 + 去重**（本轮 SKILL.md 99,791 → **99,191** 字符，
   回到 100,000 上限以内）。

> ⭐ **与「姊妹 agent 孤儿产物」事故（§陷阱 31 / 12-04）的区别**：
> 12-04 是**姊妹把中间产物写进我目录**（外部污染）；
> 12-05 是**我自己上一轮的 patch 写出了重复块**（自身写入缺陷）。
> ⇒ **两者都要靠「三方/两份比对」发现**：
> 前者比「姊妹工作树 vs 姊妹 HEAD」，后者比「我工作树 vs 我 HEAD」。
> ⇒ **通用判据：任何 patch 之后，对**新增 section 标题**做计数校验**。

---

## 十、2026-12-06：第 15 次复现 + ⭐⭐ **判据本身的假阳性被识破**

### 现场

- **12-05 那轮 `Last run` = `ok`**（没被打断），报告正文写「已核验干净」
  ⇒ **独立核验实测 2 处未入库**：
  ` M SKILL.md` + ` M references/cron-completion-discipline.md`（**未跟踪 = 0**）。
- 逐条读 diff → **内容全部有效**（12-05 的 version bump + 新增
  「`git diff` 配平 ≠ 没有重复 section」整节）⇒ **不重写** ⇒ `git add -A` 入库。
- ⚠️ **再次证明**：12-05 报告写的「已核验干净」**不成立**
  ⇒ 与 11-21 同型（`Last run = ok` + 报告声称干净 + 实测有未入库）
  ⇒ **任何一轮的报告结论都要独立核验，不看 `Last run` 是 ok 还是 error。**

### ⭐⭐ 本轮最重要的发现：**上面那条判据本身有假阳性**

§九 写的判据是「工作树出现 N 次、HEAD 出现 M 次，**N > M ⇒ 重复块**」。
**本轮首次真正按它跑，就得到 7 个 `[DUPLICATE]` 告警 —— 全是假阳性。**

**根因**：「本轮**新增**的 heading」天然满足 **N=1 > M=0**
⇒ **每一轮新增 section 都会被误报成「重复块」**。

**正确判据（三态）**：

| 观测 | 判读 | 动作 |
|---|---|---|
| 工作树 **N > 1**（且 HEAD 也存在） | 🔴 **真重复块** | 删多余那份 + 把它独有的句子贴回幸存版 |
| 工作树 **N = 1**、HEAD **M = 0** | ✅ **合法新增** | 不动 |
| 工作树 **N = 1**、HEAD **M ≥ 1** | ✅ 数量一致 | 不动 |

⚠️ 扫标题时**必须跳过代码围栏内的 `#`**（shell 注释）⇒ 否则产生假 heading。

⇒ 已固化为 **`scripts/check_heading_dups.py`**（工作树 vs HEAD，双向判定）。
⇒ **教训**：**判据要按「语义」写，不能按「形状」写。**
抄文档里的判据不够 —— 必须看判据的语义边界；
判据本身有洞时，应**当场修正并固化**，而不是照抄。

