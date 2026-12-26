# 守卫脚本的「恒红」与「归一化后再比较」：2026-12-24 实测

> 📌 **姊妹 KB 同源**：本文件与姊妹 skill 的
> `inexbot-knowledge-base/references/guard-normalization-and-false-red.md` **内容同步**
> （改一份要同步另一份）。姊妹侧若没有本文件，把本文件整份复制过去。
>
> **姊妹 KB 侧的对应条目**：其 `references/guard-script-verification.md`
> 覆盖的是「假绿」侧；**本文件补的是「恒红」侧 + 归一化比较模式**。

---

## 核心结论（一句话）

> **守卫第一次在真实目标上跑就红，不一定是「真故障」—— 很可能是「判据没区分语义等价与真实差异」。**
> **修法不是放宽判据，而是「先归一化、再比较」。**

⇒ 与 `references/guard-script-verification.md` §四 的关系：
那篇讲**方向 2「能 FAIL」**（防假绿）；
**本篇讲方向 1「不恒红」**（防假红）—— **两篇互补，缺一不可。**

---

## 一、2026-12-24 现场

### 背景

上一轮（12-23）新写了 `scripts/check_shared_file_sync.py`，
用途是把「共享文件两库内容同步」那句声明变成**可验证的**。
首版判据极简：

```python
sa, sb = sha(a), sha(b)
if sa == sb:
    print("[OK  ] ...")
else:
    print("[FAIL] ...")      # ← 判据到这里就结束了
    rc = 1
```

### 现象

本轮**第一次实跑**（真实目标 = 两库各自的工作树）：

```
[FAIL] references/batch-rewrite-safety.md   ours=f8c9aadaa784(26770) sister=3742400049e5(26765)  delta=+5
[OK  ] references/shared-proxy-service-pitfalls.md    sha12=4405749ba57d  112657 chars
=> shared files DRIFTED -- sync them before finishing the round
```

⇒ **恒红**（每次跑都 FAIL）⇒ **真故障会被淹没**（§陷阱 47 的镜像）。

### 真相：两库该文件**只差 1 行**

```
$ diff <sister>/references/batch-rewrite-safety.md <ours>/references/batch-rewrite-safety.md
4c4
< > `inexbot-open-knowledge-base/references/batch-rewrite-safety.md` **内容同步**（改一份要同步另一份）。
---
> > `inexbot-knowledge-base/references/batch-rewrite-safety.md` **内容同步**（改一份要同步另一份）。
```

⇒ 两份文件**头部都声明「姊妹 KB 同源，改一份要同步另一份」**，
而**声明里的库名路径必然互指对方** ⇒ **这一行的差异是设计使然，不是漂移。**

⇒ 这是**§陷阱 49 的已知形态**（「section 标题集合相同 + 差异行全是视角措辞 ⇒ 保留本库，不 cp」）
—— 但**探针脚本不认识这个形态** ⇒ 把它判成漂移。

---

## 二、判据的缺失：**「语义等价」这一层**

两库共享文件之间天然存在**三类差异**：

| 类别 | 是否漂移 | 探针应有的判定 |
|---|---|---|
| **视角措辞**（库名互指、KB 名称自称） | ❌ **不是** | `[OK]`（标注 perspective） |
| **真漂移**（缺一整段 / 内容不同） | ✅ **是** | `[FAIL]` + 差异摘要 |
| **文件缺失** | ✅ **是** | `[FAIL]` |

⇒ **字节比较（sha）只能回答「一样吗」，回答不了「这 5 个字符的差异算不算漂移」。**
⇒ **必须先归一化掉「视角措辞」这一层，再比。**

### ✅ 修正后的三态判据

```python
def classify(a_text, b_text):
    if a_text == b_text:
        return "identical", []
    na, nb = normalize(a_text), normalize(b_text)
    if na == nb:
        return "perspective", []          # ← 只有「视角措辞」差异 ⇒ 不是漂移
    diff = list(difflib.unified_diff(na.splitlines(), nb.splitlines(), lineterm="", n=1))
    return "drift", diff[:40]             # ← 真漂移 ⇒ 给出可读的差异摘要
```

⇒ **注意第三态的额外价值**：真漂移时**打印归一化后的 diff**，
让「哪里漂了」一眼可见 —— 而不是只给两个 sha12 让人自己去 diff。

---

## 三、⚠️ 归一化的 token **必须按长度降序**（本轮踩到的真 bug）

⚠️ **这一条是本轮最值钱的技术细节**，且它**一开始就是写错的**
⇒ 是**回归测试当场抓出来的**（见 §五）。

```python
# ❌ 错 —— Python `re` 的交替是「最左优先」(leftmost-first)
KB_NAME_TOKENS = ("inexbot-open-knowledge-base", "inexbot-knowledge-base",
                  "inexbot-open", "inexbot")
_NORM_RE = re.compile("|".join(re.escape(n) for n in KB_NAME_TOKENS))
```

⇒ 扫描文本 `inexbot-open-knowledge-base` 时，
交替引擎先匹配到**短 token `inexbot`**（它在 `inexbot-open` 之前出现）
⇒ 把它替换成 `__KB__` ⇒ 剩下 `-open-knowledge-base` ⇒
**归一化后的两份仍不相等** ⇒ 视角差异仍被判成漂移 ⇒ **假红依旧**。

```python
# ✅ 对 —— 按长度降序，长 token 先试
KB_NAME_TOKENS = sorted(
    ("inexbot-open-knowledge-base", "inexbot-knowledge-base",
     "inexbot-open", "inexbot"),
    key=len, reverse=True)
_NORM_RE = re.compile("|".join(re.escape(n) for n in KB_NAME_TOKENS))
```

### ⭐ 通则（跨语言通用）

> **凡是用「多 token 交替」做归一化/替换，token 必须按长度降序排列。**
> Python `re` / JS `RegExp` / PCRE 的交替都是**最左优先**，
> **短 token 会吃掉长 token 的前缀** ⇒ 长 token 永远匹配不上。

⇒ 同族风险：CSS 类名、命名空间前缀、日志级别名 —— 任何「前缀包含」关系都会踩。

### 💡 备选写法（不依赖排序）

若不想依赖 token 顺序，可改用**单词边界 + 一次性替换**：

```python
_NORM_RE = re.compile(r"\b(?:inexbot-open-knowledge-base|inexbot-knowledge-base|inexbot-open|inexbot)\b")
```

⚠️ 但 `\b` 在**中文紧邻 ASCII** 时（如 `（`inexbot-open`）`）语义仍需实测验证
⇒ **本库实测用「长度降序」写法**（无 `\b`、纯子串替换、行为可预测）。

---

## 四、⭐ 守卫脚本还要**参数化**（否则回归测试测不到它）

§陷阱 46 的同款纪律：**守卫必须能被指向任意目标**，
否则合成样本回归测试会「去扫真仓库」而永远绿。

本库实现（`scripts/check_shared_file_sync.py`）：

```python
ap 支持:  --repo <path>   --sister <path>   [rel_path ...]
```

⚠️ **姊妹库路径要「按被检目录推导」，不要写死**
（§陷阱 45 的移植纪律第 ④ 步）：
写死 `inexbot-open-knowledge-base` 的话，在本库里「姊妹」会解析成**自己** ⇒ 假红。

```python
def default_sister(repo):
    home = Path.home() / ".hermes/skills/productivity"
    for name in KB_NAME_TOKENS:
        cand = home / name
        if cand.exists() and cand.resolve() != repo.resolve():
            return cand
    return None
```

⚠️ **参数解析要小心**：若用 `argparse` 的 `nargs="*"` 混着 `--repo/--sister`，
**选项的「值」会被当成位置参数混进 target 列表** ⇒ 本轮首版就踩了
⇒ 改成**手写循环**逐个吃掉选项及其值，再把剩下的当 targets。

---

## 五、⭐⭐ 回归测试必须覆盖「视角措辞」这一档（本轮首跑就 FAIL）

`scripts/test_shared_file_sync_regression.py`（**5 个方向**）：

| # | 样本 | 期望 | 作用 |
|---|---|---|---|
| 1 | 完好（逐字节相同） | exit 0 | 不误报 |
| 2 | **视角措辞差异**（只差库名） | exit 0 | §陷阱 49 不算漂移 |
| 3 | **真漂移（缺一整段）** | exit 1 | 能真的抓到（12-23 现场形态） |
| 4 | 真漂移（内容不同） | exit 1 | 能真的抓到 |
| 5 | 姊妹侧文件缺失 | exit 1 | 能真的抓到 |

### ⭐ 首跑结果：**`REGRESSION_FAIL 1/5`**

```
[PASS] case=identical                      rc=0 (expect 0)
[FAIL] case=perspective-wording            rc=1 (expect 0)
      [FAIL] references/sample.md   ours=ff3e31663be1(32) sister=eafd23f70739(27)  delta=+5  (REAL drift)
            --- ours(normalized)
            +++ sister(normalized)
            @@ -1,2 +1,2 @@
            -> 姊妹 KB（`inexbot-open`）的视角
            +> 姊妹 KB（`inexbot`）的视角
```

⇒ **失败原因正是 §三 的 token 排序 bug**（归一化没生效）⇒ 修正后 **`REGRESSION_OK 5/5`** ✅

### ⭐⭐ 元教训（本轮最值钱的一条）

> **守卫脚本「跑过一次」≠「被验证过」。**
> **本轮的守卫「跑过一次」时是**红的**——而如果只看真实目标那一跑，
> 会误以为「守卫发现了漂移」并直接去「同步文件」，
> 从而**把一份 26765 字符的正确文件覆盖成 26770 字符的版本**，
> 或反复覆盖、反复被覆盖，两库陷入抖动。**
>
> ⇒ **假红守卫比假绿守卫更隐蔽**：假绿会安静地什么都不查，
> 假红会**主动做错事**（这里 = 触发错误的同步）。

### ⚠️ 与「假绿」的对照表

| | 假绿（永远 PASS） | 假红（永远 FAIL） |
|---|---|---|
| 症状 | 什么都不报 | 每次都报 |
| 后果 | 真损坏漏报（**静默**） | 真故障被淹没（**吵闹**） |
| 更隐蔽吗 | 是（没有任何信号） | 否（很吵，会引起注意） |
| 但更危险吗 | ❌ 是（漏报） | ✅ 也是（**会主动做错事**） |

⇒ **两个方向都必须有合成样本**（§陷阱 47 + 本篇）。

---

## 六、✅ 收尾时把这个守卫纳入标准序列

共享文件是**双向流动**的（两库同窗口互相 commit + push）⇒
**必须每轮在收尾时核验**，而不是「想起来才跑」。

```bash
/usr/bin/python3 $SK/scripts/check_shared_file_sync.py; echo "REAL_EXIT=$?"
/usr/bin/python3 $SK/scripts/test_shared_file_sync_regression.py; echo "REAL_EXIT=$?"
```

⇒ **回归测试也要进标准序列** —— 否则**守卫被改坏时没人知道**
（本轮若没有回归测试，§三 的排序 bug 会带着「永远红」的假象入库）。

---

## 七、📌 与既有陷阱 / 文档的关系

| 出处 | 管什么 | 本篇补什么 |
|---|---|---|
| `references/guard-script-verification.md` §四 | **假绿**侧（能 FAIL） | **假红**侧（不恒红） |
| `references/guard-script-verification.md` §四之二 | 「查不到证据」要输出**未知** | 同源思路（默认分支决定恒绿/恒红） |
| §陷阱 47 | 恒红比没脚本更危险 | **假红守卫会主动做错事**（更具体的危害） |
| §陷阱 49 | 视角措辞不算漂移（**判读层**） | **探针层**怎么实现这个判读（归一化） |
| §陷阱 46 | 新脚本入库前必须真跑一次 | 补「**跑**」要含**完好 + 视角 + 真漂移**三档 |
| `references/shared-script-sync-direction.md` | 共享脚本同步方向 | 共享**文档**同步探针的判据设计 |

---

## 八、产物位置

- 守卫：`scripts/check_shared_file_sync.py`（三态判定 + `--repo`/`--sister` 参数化）
- 回归：`scripts/test_shared_file_sync_regression.py`（5 方向，`REGRESSION_OK 5/5`）
- 本轮现场全记录：`references/crawl-state-2026-12-24.md` §三.1 / §三.2
- 通用方法论：`references/guard-script-verification.md`
