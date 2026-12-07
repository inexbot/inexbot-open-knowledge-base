# 守卫脚本的「证明力」：跑过一次 ≠ 验证过（2026-12-06 实测）

> **本文是「审计 / 守卫脚本怎么写才算被验证过」的通用方法论**，
> 不依赖具体是哪个 KB 的哪个脚本。
> 起因：2026-12-06 本库（`inexbot-open`）固化 §陷阱 44 的「标题重复块」判据时，
> **回归测试第一次跑就 FAIL** —— 脚本硬编码了仓库路径，在合成样本上跑时
> **根本没扫那个样本**，而是去扫了真仓库 ⇒ **exit 0** ⇒
> **「能抓到重复」这一条从未被验证过，而表面一切正常。**

---

## 一、问题：守卫脚本可以「永远绿」而不报错

一个**永不失败**的守卫脚本比**没有守卫**更危险，原因有三：

| 症状 | 后果 |
|---|---|
| 不会报错、不会崩、不会红 | **没有任何信号提示它无效** |
| 在生产环境恰好能工作 | 缺陷被「恰好正确」掩盖 |
| 判据逻辑从未被证明 | 一旦判据本身有 bug（如假阳性），**没有任何东西会报警** |

⇒ **「它跑起来是绿的」不是它的正确性证据。**
⇒ **要证明它能 FAIL，必须造一个「本该 FAIL」的样本。**

---

## 二、根因分类：脚本的「目标」与「判据」是两回事

一个守卫脚本有两个**可以分别出错**的部分：

1. **目标解析**（扫哪个目录 / 哪些文件 / 哪个库）—— **最容易出错，且错了不报错**
2. **判据逻辑**（什么算通过 / 什么算失败）—— 逻辑错误会表现为假阳性/假阴性

⚠️ **只跑「真实目标」时，第 1 类错误完全不可见** ——
因为真实目标恰好是它硬编码的那个 ⇒ 扫对了 ⇒ 绿。
⇒ **必须提供「把目标指到别处」的能力**，才能暴露第 1 类错误。

---

## 三、✅ 处置：守卫脚本必须**可参数化**

```python
# ❌ 硬编码 —— 回归测试无法在合成样本上跑
REPO = Path("/home/ecs-user/.hermes/skills/productivity/inexbot-open-knowledge-base")
FILES = ["SKILL.md", "references/cron-completion-discipline.md"]

# ✅ 参数化（默认值 = 本脚本所在仓库，所以日常用法不变）
ap.add_argument("--repo", default=None)    # default -> Path(__file__).resolve().parent.parent
ap.add_argument("--files", nargs="*", default=None)
```

⇒ **默认路径仍然自洽**（日常「跑一下」不用带参数），
但**测试可以把它指向任意临时目录**。

---

## 四、回归测试的「三个方向」缺一不可

| # | 样本 | 期望 | 作用 | 缺了会怎样 |
|---|---|---|---|---|
| 1 | 完好目标 | exit 0 | 不误报 | 判据写错 ⇒ **恒红**（真故障被淹没） |
| 2 | **注入本该抓到的缺陷** | exit 1 | **能真的抓到** | 逻辑从未验证 ⇒ **假绿**（漏报真损坏） |
| 3 | **一个「像但不是」的样本** | exit 0 | **不把合法情形误报** | 假阳性方向未覆盖 ⇒ 守卫会天天误报 |

⚠️ **第 2 条与第 3 条是本轮最关键的两条**：
只跑完好样本查不出**假绿**（漏报真损坏），
只跑损坏样本查不出**恒红**（判据写错 ⇒ 每次都 FAIL ⇒ 真故障被淹没）。
⇒ **两个方向都要跑。**

### 第 3 条的实例（本轮的真实 bug）

§陷阱 44 的判据原文是「工作树 N > HEAD M ⇒ 重复块」。
本轮**新增**一个 heading 后，天然满足 **N=1 > M=0** ⇒ 被误报成「重复块」
⇒ **7 个假阳性**。

**修正后的三态判据**：

| 观测 | 判读 |
|---|---|
| 工作树 **N > 1**（且 HEAD 也存在） | 🔴 真重复块 |
| 工作树 **N = 1**、HEAD **M = 0** | ✅ 合法新增（**不是重复**） |
| 工作树 **N = 1**、HEAD **M ≥ 1** | ✅ 一致 |

⚠️ 附带一条：**扫标题必须跳过代码围栏内的 `#`**（shell 注释）⇒ 否则产生假 heading。

---

## 五、可复用的模板

**守卫脚本**（`scripts/check_xxx.py`）：

```python
if args.repo:
    repo = Path(args.repo).resolve()
else:
    repo = Path(__file__).resolve().parent.parent
files = args.files if args.files is not None else DEFAULT_FILES
```

**回归测试**（`scripts/test_xxx_regression.py`）：

```python
def run(repo, files):
    return subprocess.run(
        ["/usr/bin/python3", str(SCRIPT), "--repo", str(repo), "--files"] + files,
        capture_output=True, text=True).returncode

def make_repo(tmp, body):
    subprocess.check_call(["git", "-C", str(tmp), "init", "-q"])
    (tmp / "doc.md").write_text(body, encoding="utf-8")
    subprocess.check_call(["git", "-C", str(tmp), "add", "-A"])
    subprocess.check_call(["git", "-C", str(tmp), "-c", "user.email=t@t",
                           "-c", "user.name=t", "commit", "-qm", "init"])
```

⇒ 在 `tempfile.TemporaryDirectory()` 里造一个**一次性 git 仓库**，
注入缺陷 / 注入合法变更 ⇒ 断言 exit 0 / exit 1。

---

## 六、本 skill 里的既有正范例

| 脚本 | 覆盖的方向 |
|---|---|
| `scripts/test_proxy_health_regression.py` | 5 个合成样本：增长未重载 / 健康 / 代理超前 / **真回归** / `loaded=False` |
| `scripts/test_shared_pitfalls_structure.py` | 完好文件 → 0；注入孤儿体 → 1 |
| `scripts/test_heading_dups_regression.py`（本轮新增） | 完好 → 0；注入重复 → **1**；新增标题 → 0；围栏内 `#` → 0 |

⇒ **新写守卫时照这些的结构来**：**每个判据分支都要有一个合成样本。**

---

## 七、给下一轮的自检清单

写完（或改动）任何守卫脚本后，问自己三句：

1. ☐ 它**能指向任意目标**吗？（`--repo` / `--files` / `--kb` 之类）
2. ☐ 我**造过「本该 FAIL」的样本**并确认它 FAIL 了吗？
3. ☐ 我**造过「像但不是」的样本**并确认它 exit 0 吗？

⇒ 三条都 ✅，守卫的「绿」才有证明力。
