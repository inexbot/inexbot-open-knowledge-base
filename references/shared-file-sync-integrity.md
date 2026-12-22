# 共享文件（`shared-proxy-service-pitfalls.md`）同步的完整性判据

> 2026-12-04 那轮集中踩了三个坑，**每一个都差点造成静默的知识损失**。
> 三者都属于同一类问题：**「看起来干净」不等于「内容没丢」**。
> 姊妹 KB 那份是权威版；本库这份必须与它**逐字节一致**。

---

## 一、🔴 合并脚本的 `missing=0 / lost=0` **≠ 结构完好**（2026-12-04 实测）

### 现场

姊妹 KB 新增陷阱 54/55/56，本库**无任何独有 section** ⇒ 按判据跑合并脚本：

```
$ python3 scripts/merge_shared_pitfalls.py --check
sister sections: 58 | merged sections: 59 | MISSING from merged: 0
our sections lost: 0
[CHECK MODE] no write performed.
```

⇒ **指标全绿**，看起来是教科书级的安全合并 ⇒ 写盘。

**但结构自检立刻报 FAIL**：

```
[DUPLICATE_HEADING] '陷阱 29：cron 里**不要用内联脚本** …' appears at lines [1302, 2621]
[INTERLEAVED_BODY]  … share 9 identical lines (ratio 100%)
[DUPLICATE_BLOCK]   section body of '陷阱 29 …' appears 2 times
[SUSPECT_ORPHAN]    205 sub-headings vs 57 sections
```

### 根因

姊妹把「陷阱 29」从文件中段**移到了末尾**（重编号整理），
而本库的旧副本**仍在中段** ⇒ 合并脚本按「本库独有的 hunk」把**同名 section 贴回了两遍**。

⇒ **合并脚本的判据只看「section 标题集合」**，
**它检查不出「同一个标题出现两遍」** ——
`MISSING from merged: 0` 只说明姊妹的每个标题都能在合并结果里找到，
**不说明每个标题只出现一次**。

### ✅ 判据与处置

| 观测 | 动作 |
|---|---|
| 合并后 `--check` 报 `missing=0 / lost=0` | **不能直接信** —— 继续跑结构自检 |
| 结构自检报 `DUPLICATE_HEADING` / `DUPLICATE_BLOCK` | **直接 `cp` 姊妹版**，不要继续调合并参数 |
| 本库**无独有 section**（`diff_shared_pitfalls.py` 的 `ONLY IN OURS` 为空） | `cp` 不会丢知识 ⇒ 安全 |

> 📌 **这正是共享 pitfalls §陷阱 31 的原文**：
> 「一旦报 DUPLICATE_BLOCK，优先怀疑『姊妹已吸收我们的 section 并重编号』
> → **直接 `cp` 姊妹那份**，而不是继续调合并参数」。
> ⇒ **本条只是在 §陷阱 31 之上补了「为什么合并脚本的指标会骗人」**。

### ⚠️ 动手前仍要证明「cp 不丢知识」

`cp` 覆盖前必须量化核验（2026-12-04 实测四步）：

1. **本库是否有独有 section** ⇒ `diff_shared_pitfalls.py` 的 `ONLY IN OURS` 应为空；
2. **逐 section 比正文**，剔除 emoji / 标点 / 折行差异后，
   **本库独有的「实质行」应全部为 0**；
3. **扫描 KB 身份措辞**（`本 KB` / `本库` / `姊妹 KB` / `inexbot-open`）
   ⇒ 差异项若全是**视角措辞**（姊妹写「本 KB（`inexbot`）」，本库写「姊妹 KB（`inexbot`）」）
   ⇒ 是 §陷阱 49 的假分歧，**不需要**为它做措辞改写；
4. **结构自检 + 回归测试**：`check_shared_pitfalls_structure.py` 两库均 `structure intact`
   ＋ `test_shared_pitfalls_structure.py` **两方向全绿**（完好 exit 0 / 损坏 exit 1）。

---

## 二、🔴 「姊妹 agent 在我目录里的改动」≠「姊妹的规范版」——必须**三方比对**（2026-12-04 实测）

### 现场（本轮最险的一次）

收尾 push 之后再次 `git status` ⇒ `M references/shared-proxy-service-pitfalls.md`。
但**内容对不上**：

| 检查 | 结果 |
|---|---|
| 我的工作树 | **954 行** / sha1 `169842fab09d` |
| 姊妹仓库的**规范版**（工作树 + `HEAD` 均为） | **3285 行** / sha1 `475f02b9d1ad` |
| `grep -rl` 该内容在姊妹仓库存在吗？ | **不存在**（只在我的目录命中） |
| 内容比例（归一化字符） | **27.24%**（20,207 / 74,170） |
| section 标题集合 | **57 个标题不同**（陷阱编号被整体重排：3、4、5、6、7、8… 全部换位） |
| 结构自检 | **FAIL** —— `EMPTY_SECTION`（陷阱 37 只剩 1 行正文） |

⇒ 这是**姊妹 agent 重构共享文件时写进我目录的中间产物**
（她随后把**完整版**写进了自己的仓库并 commit `787fb1a`），
**不是**她的最终成果，**更不是**任何一方的规范版。

⚠️ **若直接 `git add -A` 提交它 ⇒ 本库会静默丢掉 73% 的共享知识**
（陷阱编号全乱 + 一个空节）——
而 `git status` 只显示「一个文件被改了」，**看不出任何异常**。

### ✅ 三方比对判据（缺一不可）

| # | 检查 | 结论 |
|---|---|---|
| ① | 姊妹**工作树** sha1 vs 姊妹 **`HEAD`** sha1 | 两者相同 ⇒ **姊妹已收敛** ⇒ 她在我目录里留的**可能是中间产物** |
| ② | `grep -rl <特征串>` 该内容在**姊妹仓库**是否存在 | **不存在** ⇒ **孤儿产物，必须丢弃** |
| ③ | 量化差异（行数 / sha1 / section 标题集合 / 归一化字符比例） | 比例异常低（如 27%）⇒ **有损**，不能当「正常精简」 |

### 处置顺序

```bash
# ① 先备份（不要 rm —— policy 会拦 delete in root path）
cp references/shared-proxy-service-pitfalls.md /tmp/orphan-condensed-shared-pitfalls-YYYYMMDD.md

# ② 从版本库恢复规范版（该版本已 commit 且与姊妹 sha1 一致）
git checkout -- references/shared-proxy-service-pitfalls.md

# ③ 复核
sha1sum ~/.hermes/skills/productivity/{inexbot,inexbot-open}-knowledge-base/references/shared-proxy-service-pitfalls.md
#    两个 sha1 必须完全相同
python3 scripts/check_shared_pitfalls_structure.py     # 两库均 structure intact
python3 scripts/test_shared_pitfalls_structure.py      # 两方向全绿
```

### 💡 通则

> **「姊妹写进我目录的东西」必须先证明它是她的规范版，才能提交。**
>
> **判读捷径**：姊妹 agent 改共享文件时通常是「先在一边重构、再写完整版到她自己仓库」，
> 因此**我目录里那份可能停在中途** ⇒
> **提交前先做 ①② 两步，两步都过才谈合并方向。**

> ⭐ **本轮 `check_shared_pitfalls_structure.py` 的 `EMPTY_SECTION` 判据真的救了场**
> （它抓到了孤儿产物的空节）—— **守卫脚本不是摆设**。
> ⇒ 这也印证了 §陷阱 55：「守卫脚本自己第一次跑」= 高危时刻，
> 但**跑过并验证过的守卫，在真事故里是唯一的救命稻草**。

---

## 二之二、🔴 三方比对的**第 4 种形态**：姊妹的改动是**合法收敛版**，且**带来本库没有的新脚本**（2026-12-16 实测）

> ⚠️ **§二 讲的是「姊妹在我目录里留了孤儿中间产物」⇒ 处置是「丢弃 + 恢复」。**
> **本条讲的是同族但结论完全相反的形态**：姊妹的改动**就是她的规范版**
> （她已 commit）⇒ **处置是「照常采纳」**，而不是丢弃。
> ⇒ **同一个 `_warning: modified by sibling subagent`，两种完全相反的处置**
> ⇒ **必须靠判据区分，不能靠「看到 warning 就紧张」。**

### 现场

本轮收尾阶段 `git diff --stat` 显示：

```
 references/shared-proxy-service-pitfalls.md | 105 ++++++++++++++++++++++++++++
```

⇒ 共享文件比 HEAD **多 105 行** ⇒ 新增了「陷阱 61」「陷阱 62」两条。

### ✅ 判据（在 §二 三方比对之上再加一条）

| # | 检查 | 结论 |
|---|---|---|
| ① | 姊妹**工作树** sha1 vs 姊妹 **`HEAD`** sha1 | 两者相同 ⇒ **姊妹已收敛** |
| ② | **我方工作树 sha1 == 姊妹 HEAD sha1？** | **相等 ⇒ 是完整版 ⇒ 照常采纳**（§二那次是「不相等 + 姊妹仓库里 grep 不到」⇒ 孤儿 ⇒ 丢弃） |
| ③ | `grep -rl <特征串>` 该内容在**姊妹仓库**是否存在 | 存在 ⇒ 不是孤儿 |
| ④ | 量化差异（行数 / sha1 / section 标题集合） | 比例正常（100%）⇒ 不是有损精简 |

**2026-12-16 实测四步全部指向「合法收敛版」**：

| 核验项 | 结果 |
|---|---|
| 姊妹工作树 sha1 == 姊妹 HEAD sha1 | 均 `f0740c0e2dd1`（3643 行） |
| **我方工作树 sha1** | **`f0740c0e2dd1`** ⇒ **与姊妹 HEAD 完全一致** |
| 新增 section | 「陷阱 61」「陷阱 62」两条，编号连续 |
| 结构自检 | **PASS**（62 sections / 153 sub-headings / 3643 行） |

⇒ **处置：照常采纳**（两库保持 sha1 一致），**不丢弃**。

### ⭐ 关键分辨点：**「我方工作树 sha1 == 姊妹 HEAD sha1」是一条强证据**

> §二那次孤儿产物的特征是「我方工作树 sha1 **不等于**姊妹 HEAD sha1」。
> ⇒ **一行 sha1 比对就能把两种形态分开** ——
> **别把「姊妹写进我目录」默认当成孤儿。**

### ⚠️ 采纳前仍要逐条核实**适用性**（§陷阱 51 的分类法）

「照常采纳」≠「照着改」。姊妹写的段落常描述**她自己的脚本 / 她的 URL 形态 / 她的索引字段**：

| 陷阱 | 内容性质 | 本库是否适用 |
|---|---|---|
| 61 | 「重复块」是第 5 类损坏 —— 四问/五问校验全查不出来 | ✅ **KB 无关**（方法论）⇒ 适用 |
| 62 | 守卫脚本自己也会「假红」—— 用守卫查别人之前先用合成样本复现 | ✅ **KB 无关** ⇒ 适用 |

⇒ **判定问句仍是那句**：「**这条的前提在本库成立吗？**」
⇒ **「不适用」≠「不要同步」** —— 照常 cp 保持两库一致，但别照着改。

---

## 二之三、🔴 姊妹的共享文件更新**带来本库没有的新脚本** ⇒ 移植路径（2026-12-16 实测）

> **新增点**：§二只讲「共享**文档**」的同步。但姊妹的新陷阱**通常指向新脚本**
> —— 而**姊妹库里那一份，本库里没有**。
> ⇒ 若只同步文档，**知识进来了、工具没进来** ⇒ 判据无法执行 ⇒ 知识是死的。

### 本轮实例

姊妹的「陷阱 61」正文明确写着：
「新增守卫 `scripts/check_duplicate_blocks.py` + 回归测试 `scripts/test_check_duplicate_blocks.py`」
⇒ 姊妹库**有**这两个脚本，本库**没有**。

### ✅ 移植三步（与 §陷阱 46「移植后立刻跑一遍」同源）

```bash
# ① 先判定「脚本是否 KB 无关」—— 有无 KB 专属硬编码
#    本轮：该脚本只吃「文件路径参数」，读哪个 KB 由调用方决定 ⇒ 无硬编码 ⇒ 可直接 cp
cp <sister>/scripts/check_duplicate_blocks.py       scripts/
cp <sister>/scripts/test_check_duplicate_blocks.py  scripts/
chmod +x scripts/check_duplicate_blocks.py scripts/test_check_duplicate_blocks.py

# ② 移植后**立刻**跑一遍（§陷阱 46）：先跑回归，再跑本库真实文件
/usr/bin/python3 scripts/test_check_duplicate_blocks.py    # 必须 REGRESSION_OK
/usr/bin/python3 scripts/check_duplicate_blocks.py SKILL.md references/*.md

# ③ sha1 双向核对
sha1sum <sister>/scripts/check_duplicate_blocks.py scripts/check_duplicate_blocks.py
```

**本轮实测结果**：

| 检查 | 结果 |
|---|---|
| `test_check_duplicate_blocks.py` | **REGRESSION_OK**（4/4：完好 / 含重复段 / 模板标题 / **引用围栏**） |
| `check_duplicate_blocks.py` 跑本库真实文件 | 全部 **OK (no duplicated block)** |
| sha1 双向核对 | 两库 `431382b027bc` 一致 |

### ⭐ 为什么要写进 SKILL.md 的标准序列

「重复块」是**第 5 类损坏**，且**前面所有守卫都查不出来**：

| 守卫 | 为什么查不出 |
|---|---|
| frontmatter / 表格形态 / 快照计数 / 引用存在性 | **重复 ≠ 缺失** —— 文档只是**多了**内容，没一行是坏的 |
| `check_heading_dups.py` | 只查「**标题**重复」且只比 git HEAD ⇒ 查不到任意内容块 |
| `check_shared_pitfalls_structure.py` | 只认 `## 陷阱 N` 标题 ⇒ 对 `SKILL.md` 报 `[NO_SECTIONS]` ⇒ **「不适用」被误读成「通过」**（§陷阱 47 的变体：恒绿守卫比恒红更危险） |

⇒ **「重复」这一类必须有一个独立的守卫**，否则它就是**恒绿**的。

### ⚠️ 假红比假绿更危险（姊妹的陷阱 62 原话，跨 KB 适用）

姊妹的守卫曾对**本库的 `SKILL.md`** 报「1 处重复块（3 行）」exit 1 ——
但那 3 行其实是 **blockquote 里的围栏代码块**，命令在两处**合法复用**
⇒ **假红**。根因：`fenced_mask()` 只认**顶格**的 ` ``` `，
而 Markdown 允许 `> ```bash`（整段围栏被引用）⇒ 围栏**从未被识别**。

⇒ **通则**：**任何守卫报出的「故障」，在据此动手改文件之前，先用合成样本复现一次** ——
否则会在**完好的文件**上制造真损坏。
⇒ 姊妹已把这条修进守卫并加了第 4 个回归样本 `QUOTED_FENCE`（期望 exit 0）。

---

## 二之四、🔴🔴 移植的脚本**自身带硬编码路径** ⇒ 在新库里「姊妹」解析成**自己** ⇒ 假红（2026-12-17 实测）

> ⭐ **本条是 §二之三「移植三步」的一个补丁**：§二之三 说「移植后**立刻跑一遍**」，
> 但**「跑一遍」只证明脚本在姊妹库里能用** ⇒ **「跑通」≠「可移植」**。
> ⇒ **第 ② 步必须额外做一件 §二之三 没写的事**：**在被移植的那个库里跑它**。

### 现场

本轮从姊妹库移植 `check_skill_md_integrity.py`（「四问」完整性守卫）
⇒ 移植后跑姊妹的回归 → **REGRESSION_OK** ✅
⇒ 用 `--skill-dir` 指向**本库**跑 → **exit 1**，报 3 个 reference「不存在」：

```
[FAIL] 不存在: references/proxy-runtime-freshness.md
[FAIL] 不存在: references/proxy-slug-contract-break.md
[FAIL] 不存在: references/vitepress-v2-alpha-migration.md
```

### 根因：脚本里的「姊妹目录」是**写死的**

```python
# 姊妹库那份（原样）
DEFAULT_SKILL_DIR = Path.home() / ".hermes/skills/productivity/inexbot-knowledge-base"
SISTER_SKILL_DIR  = Path.home() / ".hermes/skills/productivity/inexbot-open-knowledge-base"
#                                                                    ^^^^^^^^^^^^^^
#                        写死指向「姊妹」—— 在姊妹库里它恰好是「自己」
```

⇒ 在**姊妹库**里跑：`skill_dir` = `inexbot`、`SISTER_SKILL_DIR` = `inexbot-open`
⇒ **一切正常**，姊妹自己**永远看不出问题**。

⇒ 移植到**本库**后跑：`skill_dir` = `inexbot-open`、
而 `SISTER_SKILL_DIR` **仍是** `inexbot-open`
⇒ 「姊妹目录」= **它自己** ⇒ **合法的姊妹交叉引用全部被判「不存在」**
⇒ **在完好的仓库上 exit 1（假红）**。

### ✅ 判据（移植时必须加查）

| # | 检查 | 命令 | 结论 |
|---|---|---|---|
| ① | 脚本里有没有**写死的库名 / 目录路径** | `grep -n "inexbot\|kb/\|home/ecs-user" <script>` | 有 ⇒ **进入 ②** |
| ② | 那个写死路径**是不是恰好等于被检目录** | 跑 `--skill-dir <本库>` | 相等 ⇒ **就是本条** |
| ③ | 报错列出的「缺失项」**在姊妹库里是否真实存在** | `ls <sister>/references/<name>` | **存在** ⇒ **假红确认**（真缺失才该报） |

> ⭐ **最省事的判法**：**把「缺失项」逐个 `ls` 姊妹库** ——
> **在姊妹库里存在的东西，不可能是「缺失」** ⇒ 必是脚本的解析逻辑错了。

### ✅ 修法（让脚本**按被检目录推导**姊妹，而不是写死）

```python
_SIBLING_SKILL_DIRS = (
    Path.home() / ".hermes/skills/productivity/inexbot-knowledge-base",
    Path.home() / ".hermes/skills/productivity/inexbot-open-knowledge-base",
)

def sister_dirs_for(skill_dir):
    """Every sibling KB dir except the one being checked."""
    target = Path(skill_dir).resolve()
    out = []
    for d in _SIBLING_SKILL_DIRS:
        try:
            if d.resolve() != target:
                out.append(d)
        except OSError:
            continue
    return out
```

调用点：`if any((d / "references" / name).exists() for d in sister_dirs_for(skill_dir)):`

### ✅ 修完的**双向**验证（不能只测一边）

| 方向 | 命令 | 期望 |
|---|---|---|
| 本库脚本查**本库** | `check_skill_md_integrity.py --skill-dir <本库>` | **exit 0**（37 个引用全在） |
| 本库脚本查**姊妹库** | `check_skill_md_integrity.py --skill-dir <姊妹库>` | **exit 0**（34 个引用全在） |
| 回归仍绿 | `test_skill_md_integrity.py` | **REGRESSION_OK**（case1 exit 0 / case2 exit 1） |

⚠️ **只测「本库查本库」会漏掉一半**：改完之后脚本仍可能对**别的库**失准
⇒ **双向都跑**才证明「按被检目录推导」真的生效。

### 💡 通则：把「可移植性」提升为移植的第 ④ 步

> **§二之三 的移植三步**：① 判定 KB 无关 → ② 移植后立刻跑一遍 → ③ sha1 双向核对
> ⇒ **本条补上第 ④ 步：④ 扫描脚本内部的写死路径，并在「被移植的那一侧」跑一次。**
>
> ⭐ **「KB 无关」有两种含义，别混**：
> - **无 KB 专属硬编码** ⇒ 逻辑对两个库都一样（§二之三 判的是这个）；
> - **不写死任何一侧的路径** ⇒ 换库运行时行为不变（**本条判的是这个**）。
>
> ⇒ **一个脚本可以「无专属硬编码」却「写死了某个库的路径」** ⇒ 两个判据**都要查**。

### ⚠️ 修本库那份，**不要替姊妹库改**

姊妹库那份**仍带硬编码** ⇒ **那是它自己 cron 的职责**（两库 cron 同窗口跑，
本 skill 不要代提交）。⇒ **在快照里点名 + 写清可采纳的修法**即可。

---

## 二之五、🔴🔴 「照常采纳」之后**还要查引用完整性** —— 姊妹新写的 section 可能引用本库没有的东西（2026-12-21）

> ⚠️ **§二之二 讲的是「判定与处置」**（合法收敛版 ⇒ 照常采纳）。
> **本条补的是「采纳之后的收尾」** —— **采纳 ≠ 结束**。

### 现场

姊妹同窗口追加「陷阱 64」到 `references/shared-proxy-service-pitfalls.md`（+60 行）。
§二之二 的四步全部指向「合法收敛版」⇒ **照常采纳**。

**但陷阱 64 的正文引用了两个本库不存在的文件**：

| 被引用的东西 | 陷阱 64 的指针 | 本库当时的状态 |
|---|---|---|
| 批量改写安全规则 | `references/batch-rewrite-safety.md` **规则 10 / 规则 11** | 只有规则 0–9 ⇒ 🔴 **断链** |
| 可复用追加脚本 | `scripts/append_shared_trap.py` | **不存在** ⇒ 🔴 **断链** |

⚠️ **陷阱 63（12-19 加的）已经引用了 `batch-rewrite-safety.md` 规则 10**
⇒ **本轮之前就已断链**，只是没人查。

### ⚠️ 为什么没有任何守卫能查出来

| 守卫 | 为什么查不出 |
|---|---|
| `check_skill_md_integrity.py`（四问） | 只查 `references/<file>.md` **文件**是否存在 ⇒ **不查该文件里有没有它引用的那一节** |
| `check_snapshot_index_coverage.py` | 只管快照文件的索引行 |
| `check_duplicate_blocks.py` / `check_heading_dups.py` | 只管重复，不管引用 |

⇒ 🔴 **「文件在，但里面没有它引用的 §N / 规则 N」= 静默断链** ——
读者点进去找不到内容 ⇒ **判据是死的**，而**所有守卫全绿**。

### ✅ 判据（采纳后必做）

> **把新增 section 里出现的每个 `references/xxx.md §N` / `scripts/yyy.py` 指针，
> 逐个在本库核对 —— ① 文件存在？② 被引用的 section 编号存在？**

| 检查 | 缺哪个 | 后果 | 难度 |
|---|---|---|---|
| ① `references/<file>.md` **文件**存在 | 文件 | 指针完全失效 | 易发现 |
| ② `references/<file>.md` **里的 §N / 规则 N** 存在 | **section 编号** | 🔴 **静默断链** | **无守卫** |

⇒ **移植两个文件**（本轮做法）：
文档 = 把姊妹缺的 section **整节**摘出来插进本库对应文件（用「规则 11 精确配对」断言写盘）；
脚本 = 直接 cp 后**改掉硬编码的姊妹路径**（§二之四 第 ④ 步）。

### ⭐ 与「移植纪律」的衔接

- **移植脚本**的硬编码路径问题 ⇒ 见 **§二之四**；
- **移植脚本的「跑什么」**（abort 用例不够，须有沙盒真追加用例）⇒ 见
  **`references/sister-write-port-and-compression-assertions.md` §二**。

---

## 三、⚠️ 同步之后还会再分叉 ⇒ sync 必须是**最后一步**（§陷阱 27 当场第二次命中）

2026-12-04 实测：本轮**已经**同步过一次（3255 行 / `d203688023f4`），
到**收尾阶段**又发现姊妹那份涨到 **3285 行 / `475f02b9d1ad`**
（她给「陷阱 56」补了「🔴 2026-12-04 再复现」小节 —— 她自己**又踩了一次** `python3 -c`）。

⇒ **两次同步之间只隔了约 15 分钟。**

⇒ **硬规则**：

1. **sync 放在所有编辑之后的最后一步**；
2. **sha1 双向核对放在最后一次 `cp` 之后**（不是第一次 `cp` 之后）；
3. **push 之后若又发现分叉 ⇒ 重新 `cp` + 重新 commit + 重新 push**，
   **不要**因为「已经 push 过了」就跳过 —— 落后一版就是落后一版。

> 📌 与「§0.11：push 之后只允许做只读操作」不冲突：
> 共享文件的再同步属于**内容变更**，因此必须**再走一轮完整的 add→commit→push**。

---

## 四、⚠️ HTTPS push **exit 124**（超时）⇒ 直接切 SSH（2026-12-04 实测）

本轮 `timeout 90 git -c http.version=HTTP/1.1 push origin main` 得到
**`PUSH_EXIT=124`**（timeout 杀掉），
且**随后的 `git fetch` 也一起超时**（整条命令撞上 180s 工具上限）。

⇒ 与 §陷阱 30 记录的「exit 0 但输出全空」是**同族的不同变体**：

| 变体 | 症状 | 处置 |
|---|---|---|
| §陷阱 30（12-01） | `exit 0` + 输出全空 | `merge-base` 判 NOT in remote ⇒ 切 SSH |
| **本条（12-04）** | `exit 124`（超时） | **别重试长超时** ⇒ 直接切 SSH |

### ✅ 处置（两条通道都要走「一次性语法」，不改 remote 配置）

```bash
# ① HTTPS：短超时，失败就别再浪费 130s
timeout 90 git -c http.version=HTTP/1.1 push origin main

# ② 切 SSH（不改动 remote 配置，避免影响姊妹 KB）
timeout 120 git push git@github.com:inexbot/inexbot-open-knowledge-base.git main:main

# ③ 核验（唯一可信的判据）
timeout 60 git fetch git@github.com:inexbot/inexbot-open-knowledge-base.git main:refs/remotes/sshcheck/main
git merge-base --is-ancestor <commit> refs/remotes/sshcheck/main && echo "IN remote"

# ④ SSH push 不更新 origin/main 追踪引用 ⇒ 手动修正显示（纯本地）
git update-ref refs/remotes/origin/main <commit>
```

⚠️ **不要用 `git remote set-url` 换成 SSH** —— 那是全局副作用，
两个 KB 的 cron 共用同一份仓库配置，改了会影响对方。

---

## 五、本轮（2026-12-04）结论清单

- 合并脚本 `--check` 报 `missing=0 / lost=0`，写盘后结构自检**报 DUPLICATE_HEADING**
  ⇒ **指标全绿 ≠ 结构完好** ⇒ 改走 `cp`（§陷阱 31）。
- `cp` 前四步量化核验（本库无独有 section / 实质独有行 0 / 仅视角措辞 / 结构+回归全绿）
  ⇒ cp 安全，两库 sha1 归一 `475f02b9d1ad`。
- 收尾阶段姊妹又扩写 ⇒ **再同步一次**（§陷阱 27 第二次当场命中）。
- 姊妹 agent 在我目录留下**孤儿浓缩版**（954 行 / 27.24% / 陷阱编号全错位 / `EMPTY_SECTION`）
  ⇒ **三方比对**识破 ⇒ 备份 + `git checkout --` 恢复 ⇒ 未入库，**零知识损失**。
- HTTPS push `exit 124` ⇒ 切 SSH ⇒ 一次成功；`merge-base` 核验 IN remote。
