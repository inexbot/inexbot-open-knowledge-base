# 轮次恢复手册：上一轮被中断 / 报告与磁盘不一致时怎么办

> **本文回答一个问题**：某轮 cron 结束后，下一轮的第 0 步到底该做什么、
> 该信什么、该重做什么。
> 来源：2026-11-21 → 11-28 连续八轮现场实测（同一类故障反复出现）。

---

## 一、核心判据：**信磁盘，不信报告**

一句话：**上一轮的报告正文是「意图声明」，磁盘上的文件才是「事实」。**

| 上一轮 `Last run` 状态 | 它的报告正文里的「已提交 / 遗留：无」 | 本轮该怎么做 |
|---|---|---|
| `ok`（没被打断） | **可能完全错误**（实测 7 次） | **无条件**独立核验 `git status` |
| `error: HTTP 429` / 超时 / 工具上限（被打断） | **一律作废**（§陷阱 14） | **无条件**独立核验 `git status` |

⇒ **两种情况的处置方式完全一样**，所以第 0 步的核验必须是**无条件执行**的，
而不是「看情况查」。**没有任何外部信号会提示你要去查。**

### 核验命令（第 0 步三连）

```bash
cd ~/.hermes/skills/productivity/inexbot-open-knowledge-base
git status -sb                                  # ① 工作树脏不脏？
git log --oneline -3                            # ② 上一轮的 commit 在不在历史里？
git ls-files --others --exclude-standard         # ③ 有没有「报告点名但从没 add」的新增物？
```

---

## 二、⭐ 被打断 ≠ 工作没入库（2026-11-21 / 11-28 两次实测）

这是最容易走错的一步：**看到 `error:` 就假设「上一轮啥也没干成」，全部重做。**

**实测对照**：

| 轮次 | `Last run` | 实测未入库处数 | 上一轮磁盘产物的质量 | 本轮动作 |
|---|---|---|---|---|
| 11-20 | `error: 429` | **0 处** | 实质工作**已入库**（顺序对：改→commit→push→写报告） | **不必补做**，只需说明「已独立核验」 |
| 11-25 | `error: 429` | **7 处** | 磁盘产物**有效**（含 11-25 快照等） | **补做** commit+push，**不重写内容** |
| 11-27 | `error: 429` | **6 处** | 磁盘产物**全部有效**（含一个「只差跑一次回归测试」的判据修复） | 补跑那**一个**测试 + commit + push |

⇒ **判读顺序（不要跳步）**：

1. **先看 `git status`** —— 不要先假设。
2. 若工作树**干净** + commit 在历史里 ⇒ 上轮实质工作已入库 ⇒ **不必补做**。
3. 若工作树**脏** ⇒ 看脏的是**什么**：
   - 是**内容有效**的产物（文档、脚本、判据修复）⇒ **补做入库即可，不要重写**。
   - 是**半截**的（括号不闭合、句子断裂、只改了注释）⇒ 才需要修。
4. **「只差跑一次测试」的产物尤其别重写** —— 跑那一次测试（几分钟），
   比重写一遍（可能引入新 bug）安全得多。

> 💡 **通则**：**「上一轮被中断」只作废它的结论，不作废磁盘上的事实。**
> **先核验事实，再决定要不要补做** —— 否则要么重复劳动，要么漏掉真缺口。

---

## 三、🔴 §陷阱 44 的根因与机制（连续八轮复现）

**现象**：报告正文写「遗留：无」，但 `git status` 里有 N 处未入库。

| 轮次 | 未入库处数 | 上一轮 `Last run` | 触发机制 |
|---|---|---|---|
| 11-21 | 5 | `ok` | 新增物排在 commit **之后** |
| 11-22 | 2 | `ok` | 同上 |
| 11-23 | 4 | `ok` | 同上 |
| 11-24 | 2 | `ok` | 同上 |
| 11-25 | 7 | `error` | 被打断（429） |
| 11-26 | 1 | `ok` | 新增物排在 commit 之后 |
| 11-27 | 6 | `error` | 被打断（429） |
| 11-28 | **3** | **`ok`** | 新增物排在 commit **之后**（⚠️ **没被打断**） |
| 11-29 | **4** | **`ok`** | 新增物排在 commit **之后**（⚠️ **没被打断**） |
| **11-30** | — | — | 本轮第 0 步即补齐入库 `03cf62f` ✅ |

> ⚠️ **11-28 与 11-29 两行是本表最关键的两行** —— 它们的 `Last run` **都是 `ok`**
> （**根本没被打断**），却**连续两轮**各有 3 处 / 4 处未入库
> ⇒ **「连续两轮 `ok` 仍漏」比「一轮 `ok` 漏」更能说明问题**：
> **没有任何信号提示你要去查**（不是「偶发」，是**结构性**）。
> ⇒ **判据仍然只有 `git status` 一个**，且必须**无条件**执行（§一）。

**机制**（关键）：`git add -u` / `git commit -a` **只暂存已跟踪文件的修改，
不碰未跟踪文件** ⇒ 报告点名的 `??` 新增物**每轮都被系统性漏掉**。

### 三条硬纪律

1. **收尾一律用 `git add -A`**（不要用 `-u` / `-a`）。
2. **核验时 `git ls-files --others --exclude-standard` 必须为空** ——
   这一步**专门**抓「新增物漏 add」，是 `git status --short` 的补充而非替代
   （`git status --short` 里 `??` 也可见，但 `ls-files --others` 更明确）。
3. **正确顺序**：**改 → commit → push → 核验远端 → 写报告**。
   报告是**最后一步的产物**，不是中间步骤。
   ⇒ **「写报告」不是「工作的最后一步」——「最后一步」是「commit + push」。**

---

## 四、收尾核验清单（写「遗留：无」之前必须逐条过）

```bash
# ① 工作树干净
git status --short                      # 必须为空
# ② 无未跟踪文件（专抓新增物漏 add）
git ls-files --others --exclude-standard # 必须为空
# ③ 报告点名的每个新增物逐个核验在库内
for f in <报告点名的每个新增物>; do
  git cat-file -e HEAD:$f 2>/dev/null && echo "OK  $f" || echo "FAIL $f"
done
# ④ 确认在远端（push 失败 ≠ 工作没入库）
git fetch <ssh-url> main:refs/remotes/sshcheck/main
git merge-base --is-ancestor <commit> refs/remotes/sshcheck/main && echo "IN remote"
```

> ⚠️ **③ 是最容易漏的一步**：它核的不是「主体工作已入库」，
> 而是**报告正文里点名的每一个新增物**。
> 根因（新增物排在 commit 之后）正是让「主体已入库」这个判据**看起来成立**的原因。

### ⚠️ 半截的改动比没改动更危险

2026-11-27 实测：收尾阶段（commit 之后）才发现判据有问题并当场改了代码
⇒ 重演了同一个结构性缺陷。**症状**：`git diff` 里只有 `-` 没有 `+`，
且 `-` 的是段落前半截 ⇒ 括号不闭合、句子断裂；而 `git diff --stat` 只显示
「1 -」，**看着像正常精简**。

⇒ **纪律**：收尾阶段发现要改代码 ⇒ **改完必须再走一遍「改 → commit → push → 核验」**，
**不要把「报告已经写完了」当作「工作已经结束了」**。
⇒ **更根本的做法**：把「每轮都会跑的东西」（如 health 检查判据）的改动
**提前到轮次中段做**，别留到收尾。

---

## 五、push 通道故障时的处置（2026-11-28 实测）

`github.com:443` **0/3 全 TimeoutError** ⇒ HTTPS push 必失败（会耗掉 130s+）。

```bash
# 定性（30 秒内出结论）
/usr/bin/python3 scripts/check_git_channel.py
# :443 UNREACHABLE + :22 OK  ->  改走 SSH 传输通道
git push git@github.com:owner/repo.git main:main
```

- **不要** `git remote set-url`（全局副作用，两个 KB 的 cron 共用仓库配置）。
- 用**一次性语法** `git push <url> <refspec>`。
- ⚠️ **socket 探针「假绿」**：同一时刻 3/3 OK 但真实 push 仍超时
  ⇒ **判据必须是「push 失败后立即复探；失败即切 SSH」**，
  不能因为探针通过就停在重试循环里。
- ⚠️ **push 失败 ≠ 工作没入库**（commit 已在本地 `git log` 可见）⇒
  用 `merge-base --is-ancestor` 判定，不要重复劳动。
- ⚠️ **push 成功后 HEAD 可能已不是你的 commit**（姊妹 KB 可能在你 push 期间又提交）
  ⇒ 不要因此判定「提交丢失」。

### ⭐ 「ahead N」可能是**追踪引用假象**，不是「没推上去」（2026-11-29 实测）

**现象**：SSH push **明确成功**（`b843df0..0493162  main -> main`），
远端核验也过（`merge-base --is-ancestor` = YES），
**但 `git status -sb` 仍显示 `## main...origin/main [ahead 4]`**。

**根因**：**SSH 传输通道（`git push <ssh-url> <refspec>` 的一次性语法）
不会更新本地的 `refs/remotes/origin/main`** —— 它只更新 `HEAD` 和远端，
`origin/main` 这个**本地追踪引用**还停在旧值 ⇒ git 拿它算 ahead/behind ⇒ **报假象**。

⚠️ **反过来也成立**：HTTPS push（走 `origin` remote）**会**更新 `origin/main`。
⇒ **同一个仓库，走 HTTPS 时 `ahead 0`、走 SSH 时 `ahead N`，两者可能同时为真**
（取决于上一次成功 push 走的是哪条通道）。

**⇒ 判读顺序（不要被 `ahead N` 吓到去重复 push）**：

```bash
# ① 真伪判据（唯一可信的）
git fetch <ssh-url> main:refs/remotes/sshcheck/main
git merge-base --is-ancestor <commit> refs/remotes/sshcheck/main && echo "IN remote"

# ② 只是修正「本地追踪引用」这个显示（不碰远端、不产生任何副作用）
git update-ref refs/remotes/origin/main <commit>
git status -sb          # 变成 `## main...origin/main`（干净）
```

⚠️ **`git update-ref` 是纯本地操作**（只改本地那条 remote-tracking ref）
⇒ **不改变远端任何东西**，也**不影响姊妹 KB**（它有自己 clone 里的引用）⇒ 安全。

> 💡 **通则**：**`git status -sb` 的 ahead/behind 是「本地追踪引用」与 HEAD 的比较，
> 不是「远端真实状态」的比较。** 判断「推上去了没有」**永远用
> `merge-base --is-ancestor` + `git fetch`**，不要用 `git status` 的 ahead 数。
> ⇒ 同族坑：**`push` 失败 ≠ 工作没入库**、**`ahead N` ≠ 没推送** —— 三者都是
> 「本地视角 vs 远端真相」的错位。

### ⭐ 接手上一轮的半截改动：**先查它是不是「半截行」**（2026-11-29 实测）

2026-11-29 本轮补做 11-28 的未入库工作时，在 `SKILL.md` 的 diff 里发现
**11-28 轮末的编辑把两个段落粘成了一行**：

```
- ... 11-25 的 7 处 / 11-26 的 1 处 / **11-27 的 6 处**）。> **11-26 那轮尤其值得记**：它的 ...
+ ... 11-25 的 7 处 / 11-26 的 1 处 / **11-27 的 6 处**）。
+ > **11-26 那轮尤其值得记**：它的 ...
```

⇒ **`git diff --stat` 只显示「1 -」，看着像正常精简**（§陷阱 44 记录的判据）。
⇒ **这是「继承来的半截」，不是「自己写的半截」** ⇒ 处置同「自己写的半截」：
**修好再入库**，但**不要重写整个文件**。

**⇒ 第 0 步核验时，除了看 `git status` 还要看 diff 的形状**：

```bash
git diff --stat                      # 有没有「只有 - 没有 +」的可疑条目？
git diff <file> | grep '^+' | head   # 逐条确认新增侧是不是完整的
```

⚠️ **判读**：若某个 hunk **只有 `-` 行、没有对应的 `+` 行**，
那**大概率是半截编辑事故**（段落前半截被删、后半截被粘到同一行）
⇒ **必须逐行读那个 hunk**（不要只看 `--stat`）⇒ 修好再 commit。

> 💡 **通则**：**「继承来的改动」和「自己写的改动」要用同一把尺子检查** ——
> 半截行、括号不闭合、句子断裂，在哪一轮产生的不影响它现在的危害。

---

## 六、本轮实操记录（2026-11-28 / 2026-11-29）

### 2026-11-28
- 第 0 步发现 11-27 有 **6 处未入库**（11-27 `Last run` = `error: HTTP 429`）
- 处置：补跑 `test_proxy_health_regression.py`（**5/5 通过**）→ commit `81e45f0`
  → HTTPS :443 不通 → SSH push → `merge-base --is-ancestor` = YES
- 本轮自己的文档再分两次提交：`cff10ed`（快照 + SKILL.md）+ `b843df0`（e2e 结果回填）
- ⇒ **分多次提交是可以的，但每一次都要单独 push + 核验**；
  **最后一次 push 后要重新核验「报告点名的每个新增物」**。

### 2026-11-29
- 第 0 步发现 11-28 有 **3 处未入库**（11-28 `Last run` = **`ok`** ⇒ §一 的核心实证再添一条）
- **开跑时仓库状态是 `ahead 3`** —— 11-28 那轮的 commit **在本地但没上远端**
  ⇒ ⚠️ 「工作没入库」与「commit 在本地但没推送」是**两件不同的事**，
  本轮**两个都要处理**（前者补 commit，后者补 push）
- 处置：两新增物**内容有效**（已实跑验证）⇒ 直接入库；`SKILL.md` 有**半截行**
  ⇒ 修好再入库 → commit `0493162`
- ⚠️ **HTTPS push 失败**（`Failed to connect to github.com port 443 after 130310 ms`）
  而 `check_git_channel.py` 的 :443 探针 **3/3 OK** ⇒ **又一次「假绿」** ⇒ 切 SSH → 一次成功
  ⇒ **顺带补推了 11-28 遗留的 3 个 commit**（`81e45f0` / `cff10ed` / `b843df0`）
- ⚠️ **push 成功后 `git status -sb` 仍显示 `ahead 4`** ⇒ **追踪引用假象**（见 §五）
  ⇒ `merge-base` 判真伪 + `git update-ref refs/remotes/origin/main <commit>` 修正
- 本轮自己的文档再提交一次：`18efbee`（11-29 快照 + FLOOR 上调 + 共享文件同步）
- ⇒ **收尾核验清单（§四）全部过**：工作树干净、无未跟踪、
  报告点名的 **8 个新增物**逐个 `git cat-file -e HEAD:<f>` 全 OK、
  `merge-base --is-ancestor` = IN remote

### 2026-11-30
- 第 0 步发现 11-29 有 **4 处未入库**（11-29 `Last run` = **`ok`** ⇒ **连续两轮 `ok` 仍漏**）
- 处置：逐条读 diff 确认**内容全部有效**（**无半截行事故** —— 每个 hunk 都有完整 `+` 侧）
  ⇒ **不重写任何内容** → `git add -A` + commit `03cf62f`
- ⚠️ **HTTPS push 撞上 60s 工具超时** ⇒ 按 §陷阱 30 既定判据**不重试长超时**，
  直接切 **SSH 传输通道** → **一次成功**（`18efbee..e46596a`）
- ⚠️ **push 成功后 `git status -sb` 仍显示 `ahead 1`** ⇒ **追踪引用假象**（见 §五）
  ⇒ `merge-base --is-ancestor` 判真伪（= IN remote）+ `git update-ref` 修正显示
- ⭐ **共享文件同步 = 「姊妹是严格子集」的情形**（姊妹 51 sections / 本库 50，
  姊妹独有 1、本库独有 0）⇒ 直接 cp 覆盖 → 两库 sha1 归一 `769d3fe0f5c792be74dae0f0d1463fb7d323c30f`
  ⇒ **但姊妹新增的陷阱 51 对本库不适用**（本库无 `refresh_drift.py`、
  proxy `url_suffix_mode: none`、`index.json` 里 `url_suffix` 出现 0 次）
  ⇒ ⚠️ **照常 cp，但别照着改** —— 详见 `references/shared-pitfalls-applicability.md`
- 本轮自己的文档再提交两次：`e46596a`（11-30 快照 + SKILL.md 瘦身）+ `ec96c9d`（回填 e2e 12/12）
- ⇒ **收尾核验清单（§四）全部过**：工作树干净、无未跟踪、
  报告点名的 **4 个新增物**逐个 `git cat-file -e HEAD:<f>` 全 OK、
  `merge-base --is-ancestor` = IN remote（远端 HEAD = `ec96c9d`）
