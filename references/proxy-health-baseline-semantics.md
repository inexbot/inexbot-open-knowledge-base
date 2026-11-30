---
name: proxy-health-baseline-semantics
description: "为什么 check_proxy_health.py 用「floor + target」两个数，而不是一个 baseline —— 以及 KB 增长后如何避免健康检查假报故障。"
version: 1.0.0
metadata:
  hermes:
    tags: [knowledge-base, proxy, health-check, false-positive, trap-47]
    category: productivity
    related_skills: ["inexbot-open-knowledge-base", "inexbot-knowledge-base"]
---

# 健康检查的基线语义：floor + target，而不是单一 baseline

**2026-11-27 实测**（本 KB cron 轮次，爬取使 KB 从 832 涨到 944 时踩到）。

## 问题：单一 baseline 会在每次 KB 增长后假报故障

`check_proxy_health.py` 原本的判据是：

```python
ok = docs >= baseline and loaded     # baseline = 当时的 docs 数
```

而运维惯例是「**每次良性增长都把 baseline 往上 patch**」（SKILL.md 里明写了这条）。

两个事实叠加 ⇒ **每次 KB 增长，健康检查都会在重载窗口内误报故障**：

| 事实 | 说明 |
|---|---|
| proxy 每 **5h** 才自动重载索引 | 爬完的那一刻，proxy 内存里还是**旧索引** |
| baseline 被 patch 成**新值** | `docs`（旧） < `baseline`（新） ⇒ 判 DIFF ⇒ **exit 1** |

⇒ 2026-11-27 实测：磁盘 944 / 内存 832 / baseline 944 ⇒ **exit 1**，
但这是**完全正常的状态**（13:06:34 的自动重载会把 944 送进去）。

⇒ **更危险的是它会一直红**：在下次自动重载之前（最长 5 小时），
每一轮 cron 跑这个脚本都会得到 exit 1 ⇒ **真故障被淹没**
（这正是 SKILL.md §陷阱 47 的镜像：判据写错 ⇒ 每次都报 FAIL）。

## 解法：floor + target 双阈值

把「一个期望值」拆成两个语义不同的数：

| 名字 | 含义 | 本轮实例 |
|---|---|---|
| **FLOOR**（`BASELINES`） | 上一个 **known-good** 索引的 docs 数 —— **下限** | 944（2026-11-29 从 832 上调） |
| **TARGET**（磁盘 `index.json` 条数） | 下次自动重载后 proxy **将会**服务的 docs 数 —— **目标** | 944 |

判据：

```
loaded is False                  -> FAIL   (proxy 看不到索引)
docs >= FLOOR                    -> 健康
docs >= TARGET (磁盘)             -> 健康
docs <  FLOOR 且 docs <  TARGET   -> FAIL   (真回归：sidebar 抽取挂了)
docs <  TARGET 但 >= FLOOR        -> 健康，标注 "awaiting 5h auto-reload"
```

⇒ **「内存落后于磁盘」不再被当成故障**；只有「**比上一个好状态还差**」才是故障。

### ⭐ 什么时候可以把 FLOOR 往上抬（2026-11-29 补充）

**FLOOR 的语义是「上一个 known-good 索引的 docs 数」** ⇒ KB 稳定增长后应该跟着抬，
否则**回归信号会被静默削弱**。

**判据（两个条件都要满足）**：

1. **磁盘 index 连续多轮逐字节相同**（本轮：11-27 / 11-28 / 11-29 三轮全为 IDENTICAL），
2. **proxy 内存 == 磁盘**（本轮：944 == 944）⇒ 说明**不是重载窗口**，是真正的稳态。

⇒ 满足后才把 FLOOR 抬到新值（本轮 832 → 944）。
**不满足就抬 ⇒ 重载窗口（内存 < 磁盘）会被误报成真回归。**

💡 **为什么值得抬**：FLOOR 停在 832 时，**832–944 之间的任何下降都不会被报出来**
—— 比如 sidebar 抽取部分失败掉到 900，健康检查仍然绿灯。
⇒ FLOOR 抬到 944 后，**「掉到 944 以下」就是回归**。

⚠️ **抬 FLOOR 之后必须重跑回归测试**（`scripts/test_proxy_health_regression.py`）——
本轮就踩到了：**测试 fixture 把 832 硬编码在 payload 里**，
FLOOR 一抬 ⇒ 第 1 个用例（memory=832）变成「memory < floor 且 < disk」= **真回归**，
而用例仍期望 exit 0 ⇒ **测试报 FAIL**。

⇒ ⚠️ **那个 FAIL 是「测试陈旧」而不是「检查器坏了」** —— 但它正是本文件存在的意义：
**fixture 钉在魔法数字上，就会悄悄不再测它本来要测的不变量。**
⇒ **已修**（2026-11-29）：测试改为**从 `cph.BASELINES` 推导 fixture**
（`FLOOR` / `DISK = FLOOR + 50` / `REGRESS = FLOOR - 50`）⇒ **对 FLOOR 变化免疫**。

> 💡 **通则**：**测试 fixture 应当测「关系」而不是「数字」**。
> 一旦 fixture 里出现裸的 `832` / `944`，它就会在某次基线调整时变成假警报。

### ⭐⭐ 这不是「本检查特有」的坑 —— 是**所有带基线的测试**的通用坑

抬 FLOOR 时踩到的「fixture 硬编码旧基线 ⇒ 用例语义翻转 ⇒ 报假 FAIL」，
**与具体数字、具体脚本无关** —— 任何「判据里有一个会变的常量」的测试都有这个风险。

**通用的两条纪律**：

| 纪律 | 具体做法 |
|---|---|
| **① fixture 从被测模块推导，别复制常量** | `FLOOR = cph.BASELINES["inexbot-open"]`（**import 源**）<br>而不是 `FLOOR = 832`（**抄一份**） |
| **② fixture 表达「关系」，不是「绝对值」** | 用 `DISK = FLOOR + 50` / `REGRESS = FLOOR - 50` 表达「磁盘比 floor 高」「内存掉到 floor 以下」<br>而不是写死 `944` / `100` |

⚠️ **判读「测试报 FAIL」的三分法**（本轮实际用到）：

| 症状 | 结论 | 动作 |
|---|---|---|
| 用例的**语义**仍成立（关系没变），但数字过期 | **测试陈旧** | **改 fixture**（从源推导）—— 不要改判据 |
| 用例的关系**本来就该翻转**（例如 floor 抬过后，「memory=旧 floor」确实变成了真回归） | **判据是对的** | **接受新行为**，重写用例的「关系」表达 |
| 判据本身逻辑错（不误报、也不报出真故障） | **判据坏了** | 修判据（这才是 §陷阱 47 的正题） |

⇒ 💡 **先分清「哪一层错了」再动手** ——
本轮是第 1 行（测试陈旧），但**表象与第 3 行（判据坏了）完全一样** ⇒
不查清楚就改判据，会把一个正确的判据改坏（§陷阱 46 的同族坑）。
**判据一侧有回归测试兜底时，先跑回归测试看它报什么。**

### 顺带：这个坑在**姊妹 KB**那边同样存在

姊妹 KB `inexbot-knowledge-base` 的 `check_proxy_health.py` 若也是 floor 模型，
**它的 `BASELINES` 与它自己的回归脚本也要用同样的推导方式**，
否则姊妹下一次调基线时会踩同一个坑（两边跑同一个 proxy，
但**判据是各自脚本负责的** ⇒ 不会互相传染，但会各自踩）。

### 为什么不能只把 baseline patch 成旧值（floor）

那样确实能消掉假阳性，但会**丢掉一个真实信号**：proxy 若因重载链断裂而
永远停在旧索引，内存值就永远 < floor ⇒ 除非重载链断裂正好低于 floor，
否则**报不出来**。

floor + target 保留了这个信号（`docs < FLOOR` ⇒ 真的坏了）。

## ⭐ 必须用合成样本回归验证（否则会变成「恒绿」）

§陷阱 47 说「恒红」危险；**镜像的「恒绿」同样无用** ——
一个从不报 FAIL 的检查等于没有检查。

⇒ `scripts/test_proxy_health_regression.py` 用 **5 个合成样本**覆盖两个方向：

| 用例 | 期望 exit | 覆盖什么 |
|---|---|---|
| 增长 + proxy 尚未重载（memory == floor < disk） | **0** | 不误报正常重载窗口 |
| 健康（memory == disk == floor） | **0** | 基本正确性 |
| proxy 超前于磁盘（memory > disk） | **0** | 上游缩容后不误报 |
| **真回归**（memory < floor 且 < disk） | **1** | **必须能报出来** |
| `loaded=False` | **1** | proxy 读不到索引 |

```bash
/usr/bin/python3 ~/.hermes/skills/productivity/inexbot-open-knowledge-base/scripts/test_proxy_health_regression.py
```

⚠️ **两个方向都要跑**：只跑「完好样本」查不出**假绿**（漏报真故障），
只跑「故障样本」查不出**恒红**。
（§陷阱 47 的方法论，对本检查的移植。）

## 对姊妹 KB 的建议

姊妹 KB `inexbot-knowledge-base` 的同名脚本若仍是「单一 baseline + 往上 patch」
的写法，**会有同样的假阳性问题** —— 她每次 KB 增长后也会红。
⇒ 本库已修好并提供回归脚本，**建议姊妹 KB 同步**（两边跑的是同一个 proxy，
但判据各自的脚本负责）。

## 关联

- SKILL.md §陷阱 47（审计脚本「恒定红灯」比「没有脚本」更危险）
- SKILL.md §陷阱 20 / 「什么时候该 restart proxy」（内存≠磁盘属正常重载窗口）
- `scripts/check_reload_timer.py`（判定重载链是否还活着 + 下次重载时刻）
