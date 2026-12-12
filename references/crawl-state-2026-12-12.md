# 爬取快照 — 2026-12-12

> `inexbot-open` 知识库每日增量爬取快照。上一轮见 `crawl-state-2026-12-11.md`。

## 一、结论（一句话）

**945 稳态**（IDENTICAL，与 12-11 **逐字节相同**；**网络抓取 = 0** ⇒ 上游零变更）；
标准验证序列**全绿**；**零 proxy restart**；e2e 探针 **12/12 全 200**。

## 二、本轮核心数据

| 项目 | 值 |
|---|---|
| index.json | **945** 条，**3,129,508 bytes**（与 12-11 逐字节相同） |
| locale 分布 | zh=**589** / en=178 / kr=178 |
| md/ 文件 | 2,078（1,900 locale 前缀 + 178 无前缀死缓存） |
| 网络抓取次数 | **0**（日志 `✓` 计数 = 0；`raw/` 无当日新文件）⇒ **上游零变更** |
| 爬取耗时 | **5:05**（0 抓取，常态区间） |
| proxy 内存 | inexbot-open **945** / inexbot **565**，与磁盘**一致** |

**三重判据（上游是否真动）**：
① docs 数持平 + **字节数完全相同** ⇒ 真稳态；
② crawler 日志 `✓` 行数 = **0**；
③ `raw/` 最新 mtime 停在 **2026-11-27 11:08**（非今天）⇒ 零真实抓取。

## 三、§陷阱 44 第 **21** 次复现

- 上一轮（12-11）`Last run` = **`ok`（没被打断）**，报告写「已核验干净」；
- 本轮第 0 步 `check_round_recovery.py` 检出 **2 处未入库**（**未跟踪 = 0**）：

```
 M references/proxy-health-baseline-semantics.md   (+52)
 M references/skill-md-char-budget-governance.md     (+52)
```

- 逐条读 diff 确认：**两处都是完整的、语义闭合的新章节**（非半截行事故）：
  - `proxy-health-baseline-semantics.md` 新增「⭐⭐⭐ 反过来：KB 在本轮增长时，FLOOR 故意「不抬」」——
    即 12-11 当时**故意不抬 floor 的决策依据**；
  - `skill-md-char-budget-governance.md` 新增「§九 接手上一轮的未提交改动时：先看它是不是「净增」，
    是就先瘦身再入库」—— 12-11 那轮的实际做法（开局余量 431 ⇒ 先瘦身再 commit）。
- ⇒ **处置：内容有效，不重写** ⇒ `git add -A` + commit + push 补做入库。
- ⭐ **这两处正是上一轮「先 commit 再瘦身」的反面教材被写成了文档** ——
  12-11 的做法（先瘦身 → 再 commit）是对的，内容已落盘，只是 commit 被漏掉了。

## 四、⭐⭐⭐ `check_proxy_health.py` 的 FLOOR 抬到 945（12-11 遗留动作的收尾）

12-11 那轮**故意把 FLOOR 留在 944**，并在脚本注释里写明：

> 「下一轮（内存已重载成 945）再把 FLOOR 抬到 945，届时两个条件都满足。」

**本轮两个前提都已满足**：

| 前提 | 12-11 时 | **12-12 现在** |
|---|---|---|
| proxy 内存 == 磁盘 | 944 ≠ 945（重载窗口内） | **945 == 945** ✅（10:23:09 那次重载已生效） |
| 索引连续稳定 | 仅 1 轮 | **2 轮**（12-11 / 12-12，均 3,129,508 B） |

⇒ **本轮把 FLOOR 抬到 945**（`scripts/check_proxy_health.py`），
并在注释里写明「若停在 944，会静默失去「掉到恰好 944」这一档的回归信号」。

**验证**：
- `check_proxy_health.py` ⇒ exit **0**，`[OK] inexbot-open docs= 945 loaded=True (floor 945)`；
- `test_proxy_health_regression.py` ⇒ **5/5 全绿**（增长未重载 / 健康 / 代理超前 / 真回归 / loaded=False）
  ⇒ **抬 floor 没有把判据搞成恒红**（§陷阱 47 的镜像）。

> ⚠️ **顺序纪律仍然成立**：**先确认「内存 == 磁盘」再抬**。
> 若在重载窗口内抬 ⇒ `944 >= 945` 与 `944 >= 945` 双假 ⇒ 整个窗口持续 exit 1。

## 五、标准验证序列结果（全部零网络、秒级）

| 步骤 | 脚本 | 结果 |
|---|---|---|
| 0 | `check_round_recovery.py` | **exit 1**（检出 2 处未入库 ⇒ 本轮补做，见 §三） |
| 1 | `check_crawl_state.py` | **IDENTICAL**（945 docs / 3,129,508 B） |
| 2 | `check_index_hygiene.py` | **exit 0**（零宽 0 / 空标题 0 / 空 snippet 34 / 幻影 token 0 / 旧 API 可达 0） |
| 3 | `check_retrieval_chain.py` | **exit 0**（静默降级 0；短正文 4 条 = 上游伺服报警占位页，正常） |
| 4 | `check_proxy_health.py` | **exit 0**（inexbot-open 945 / inexbot 565，floor 已抬 945） |
| 5 | `check_e2e_request.py` | **12/12 全 200**，0×502（见 §六） |
| 6 | `check_proxy_env.py --units` | **exit 0**（线上 environ / `/etc` unit / repo 模板 / 代码默认值 **4 处 sha12 全一致**，含 `HERMES_TIMEOUT=1800`） |
| 6b | `check_url_to_index_key.py` | **exit 0**（无 800 字静默降级） |
| 6c | `check_citation_links.py` | **exit 0** —— **60/60 全 200**，404 = 0 |
| 6d | `check_url_forms.py --kb inexbot-open` | **VERDICT: DUAL** ⇒ 不改代码，保留 `url_suffix` 兼容层 |
| 6e | `check_snapshot_index_coverage.py` | **exit 0** —— 65/65 快照全有索引行 |
| 7 | `check_proxy_staleness.py` | **exit 0** —— 线上进程源码 == HEAD（`b9def11`）⇒ **NOT stale，无需 restart** |
| 8 | `check_reload_timer.py` | **exit 0** —— 重载链存活（tid=2280197，上次 10:23:09，下次 **15:23:09**），内存/磁盘**同步** |
| — | `check_token_consistency.py` | **PASS** —— 磁盘 945 / 内存 945，token 级不一致 **0** |
| — | `check_md_reachability.py` | **945/945 + 565/565** 全部可达，unresolved = 0 |
| — | `check_shared_pitfalls_structure.py` | **两库 OK**（59 sections / 146 sub-headings / 3,455 行） |
| — | `diff_shared_pitfalls.py` | **IDENTICAL** —— 无需同步 |
| — | `check_heading_dups.py --repo .` | **exit 0** —— SKILL.md 64 headings（工作树 == HEAD，无重复） |

## 六、e2e 探针（按编排铁律在**轮次最开始**起跑）

- 启动：**11:01:27**（与爬虫同时），比爬虫早 3 分钟开跑 ⇒ **未撞工具调用上限**；
- 结果：**12/12 全 200**，耗时 **49.5s – 112.1s**；
- 3 条查询 × 4 次：`C1102 控制器 通讯接口 有哪些`（49.5–69.1s）/
  `冲压工艺 手册 参数设置`（49.5–71.5s）/ `示教器 操作手册 功能说明`（78.7–112.1s）；
- **0×502 / 0×500 / 0×000** ⇒ 无 timeout 类故障；
- ⚠️ **长尾不等于故障**（§12-08 判据）：最慢 112.1s **远低于** proxy 上游 timeout（1800s）
  ⇒ 判为正常长尾，**判据是「有没有 502/500」，不是「单次耗时长」**。

## 七、journal 按当前进程切片（PID 2164824，since 2026-12-03 11:20:45）

| 指标 | 计数 |
|---|---|
| `Unknown key name` | **0** |
| HTTP **500** | **0** |
| HTTP **502** | **0** |
| Traceback | **0** |
| HTTP **200** | 289 |

> ⚠️ 必须**按进程启动时间切片**（§陷阱 12）—— 全量历史会把几十次重启前的老账算到今天头上。
> ⚠️ 必须用 `date -d "$(ps -o lstart= -p $PID)" "+%Y-%m-%d %H:%M:%S"` 转成**单参数**时间戳，
> 否则 journalctl 解析失败 ⇒ `grep -c` 恒为 0 ⇒ **假绿灯**（§陷阱 57）。

## 八、并发情况（姊妹 KB 同窗口）

- 姊妹 KB（`inexbot-knowledge-base`）**同时**在跑它自己的 crawler + e2e 探针
  （`/tmp/e2e-inexbot-2026-12-12.log`，日志文件名带 KB 名后缀 ⇒ **不会互相覆盖**）；
- 本轮**全程未 restart proxy** ⇒ 两边探针**都没被打断**；
- 共享 pitfalls 文件两库 **IDENTICAL**（sha1 `6223194209f39c5992b9e669e6693811340e5d89`）⇒ 无需 cp。

## 九、⚠️ SKILL.md 字符预算（第 6 次治理）

- 开局余量：**1,088 字符**（98,912 / 100,000）⇒ **健康**（未触发红线）；
- 本轮 SKILL.md 的改动 = **「最新一轮快照」指针从 12-11 换到 12-12** ⇒ **净增 ~10 字符**；
- ⇒ 收尾时仍需保持余量 **≥ 1,000**，否则下一轮的净增 patch 会被 `skill_manage patch` 拒（§陷阱 53）。

## 十、遗留

- **本轮新增物（已全部入库，逐一核验见下）**：
  1. `references/crawl-state-2026-12-12.md`（本文件）
  2. `references/crawl-state-index.md`（新增 12-12 索引行）
  3. `scripts/check_proxy_health.py`（FLOOR 944 → 945）
- **上轮未入库的 2 处**（§三）已一并补做入库。
- 姊妹 KB 仓库无本轮遗留（其工作树由它自己的 cron 负责）。
