# 端到端请求探针（`scripts/check_e2e_request.py`）

**唯一能抓到「proxy → gateway → LLM」整条链路故障的检查。**

来源：姊妹 KB `inexbot-knowledge-base` 2026-10-31 编写，本 KB 2026-11-01 移植。

## 为什么前 4 步不够

2026-10-31 姊妹 KB 发现了一个**真实用户故障**：proxy 转发到 gateway 的 read timeout
被硬编码成 120s，而 KB 注入后 system prompt 达 12k–20k 字符、gateway 实测需 **30–140s**
→ 用户查「冲压工艺手册参数」这类**命中长手册**的问题时**随机 502**（实测 2/4 失败，
2 次精确卡在 120.1s）。

**当时所有常规检查全绿**：

| 检查 | 结果 |
|---|---|
| `/health` | ✅ `{"status":"ok", ...}` |
| `check_retrieval_chain.py` | ✅ 正文命中，无 800 字降级 |
| 引用链接实网抽样 | ✅ 12/12 HTTP 200 |
| md slug 契约 | ✅ 558/558 |

**只有真正打一次完整请求才暴露。** 所以这步不能省，也不能用前 4 步替代。

## 用法

```bash
/usr/bin/python3 ~/.hermes/skills/productivity/inexbot-open-knowledge-base/scripts/check_e2e_request.py
# 默认每查询打 4 次，共 3 个查询
/usr/bin/python3 scripts/check_e2e_request.py --runs 6
/usr/bin/python3 scripts/check_e2e_request.py --query "冲压工艺 手册 参数设置"
/usr/bin/python3 scripts/check_e2e_request.py --gateway-probe   # 额外直打 8642 量真实耗时
```

⚠️ **必须用 `/usr/bin/python3`** —— 沙盒 `python3` 没装 flask / requests。
⚠️ **客户端 timeout 必须 > proxy 的上游 timeout**（**现 1800s**，2026-11-05 起；
`HERMES_TIMEOUT` 环境变量可覆盖）→ 默认 **1860**，别调小。
⚠️ **timeout 类故障是随机的** —— 单次 200 **不能**证明通过，必须连打多次。

> 📌 **「现值」只在本文件这一处维护** —— 别的 reference 里若也写了 timeout 数值，
> 应当指向本行而不是复述一份（数值是易漂的，判据才是长期有效的）。
> ⚠️ **2026-12-18 实测**：本文件此前还写着「现 300s」「用 `-m 360`」，
> 而上游早已是 1800s ⇒ 与 SKILL.md 里另一处 `-m 1860` 互相矛盾 ⇒ **已更正**。
> 详见 `references/skill-md-char-budget-governance.md` §九之五。

## 原理

脚本故意用**不存在的 model**（`definitely-not-a-real-model-xyz`），
让 gateway 快速拒绝，从而**快速区分两条路径**：

```
proxy_request() → search_all_kb() 先跑 → 再转发 gateway
                        │
                        ├─ 抛异常 → Flask 默认处理器 → HTTP 500（快，几秒）
                        └─ 成功   → 转发 gateway → 502（gateway 超时）或 200
```

## 状态码判读表

| 现象 | 含义 | 动作 |
|---|---|---|
| **200** | ✅ 全链路通 | 但**单次不作数**（timeout 类是随机的） |
| **500** | 🔴 **检索真的崩了** | slug 契约断裂 / index 读取异常 → 查 `_md_slug_candidates()` 与 crawler `slugify()` |
| **502** | gateway 侧超时，**检索多半成功** | 量网关真实耗时；> proxy timeout 就必然 502，与 KB 无关 |
| **RemoteDisconnected** | ⚠️ **大概率被并发 restart 打断** | 查 PID + journal，**不是**检索故障 |
| **000 / ERR** | 客户端 timeout 给太小 | 用 `-m 1860`（proxy 上游是 **1800s**） |

> 📌 完整版（含并发 restart 判读）见 `references/shared-proxy-service-pitfalls.md` §陷阱 1、3、10。

## 判读「502 是 timeout 还是真慢」

直接打 gateway 绕过 proxy，用真实注入量级的 system prompt：

```bash
# 小 prompt ~1.4s；12k 字符 KB prompt ~64s；35k 字符 ~135-161s
```

只要**真实耗时 > proxy 的 timeout**，就必然 502 —— **与检索无关**。

## 2026-11-01 实测（证明 timeout 修复已上线）

本 KB 移植后连打 11 次，**11/11 HTTP 200**：

```
69.9s / 36.4s / 28.8s / 67.5s / 143.6s   ← 143.6s 在旧 120s 上限下必然 502
32.2s / 50.4s / 55.8s / 67.4s / 70.5s / 88.5s
```

→ 证明姊妹 KB 的 proxy commit `a331618`（`HERMES_TIMEOUT` 默认 300s）**已在线上生效**。

## ⭐⭐ 2026-12-18 实测：**长尾耗时的归因** —— 同一组查询内差 3.8 倍，是「并发」不是「故障」

本轮 e2e **12/12 全 200**，耗时 **64.6 – 644.2s**：

| 查询 | 4 次耗时 |
|---|---|
| C1102 控制器 通讯接口 有哪些 | 132.7 / 171.6 / **644.2** / 75.3 |
| 冲压工艺 手册 参数设置 | 68.1 / 66.2 / 80.7 / 64.6 |
| 示教器 操作手册 功能说明 | 107.6 / 113.1 / 93.4 / 97.3 |

⚠️ **最慢一次 644.2s，同组另 3 次只有 75–172s（差 3.8 倍）**
⇒ 单看最大值会以为「快撞上上游 timeout 了」⇒ 但 **644.2s ≪ 1800s** ⇒ 未触发 502。

### ✅ 归因判据：**同组内方差 + 并发探针存在**

```bash
ps -eo pid,etime,cmd | grep -E "[c]heck_e2e|[c]heck_retrieval"
# 两个 KB 的 cron 同窗口 11:00 ⇒ 两个探针同时压同一个 gateway
```

⇒ **两个 KB 的 cron 同窗口跑**（姊妹 KB 也起自己的 `check_e2e_request.py`）
⇒ 两者**共享同一个 gateway** ⇒ **彼此的请求会互相拉长**。
⇒ 姊妹库那轮的日志在 `/tmp/e2e-<日期>.log`，本库在 `/tmp/e2e-open-<日期>.log`
（**日志文件名必须带 KB 名后缀**，否则输出互相覆盖、无法归因）。

### ⚠️ 判读要点

| 现象 | 判读 |
|---|---|
| 单次耗时 ≪ 上游 timeout（1800s），且**同组方差大** | ⭐ **正常长尾**（并发所致）⇒ **不是故障** |
| 单次耗时**逼近或超过**上游 timeout | ⚠️ 真风险 ⇒ 查 gateway 侧真实耗时 + 是否该调 `HERMES_TIMEOUT` |
| 出现 **502 / 500 / 000** | 🔴 **才是故障**（与耗时无关） |

⇒ **判据是「有没有 502 / 500 / 000」，不是「单次耗时长」**。
⇒ 反过来：若客户端 timeout 给小了（< proxy 上游 1800s），这种长尾会被
**客户端先掐断** ⇒ 拿到假 `000`（exit 28）⇒ 误判成故障
⇒ 这正是「客户端 timeout 必须 > proxy 上游 timeout」的意义（见上方用法节）。
