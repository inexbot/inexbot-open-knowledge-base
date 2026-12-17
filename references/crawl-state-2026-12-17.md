# 爬取快照 —— 2026-12-17（`inexbot-open`）

> 第 0.5 步量 SKILL.md 字符预算：**98,829 字符 / 余量 1,171** ✅（未触发红线；本轮压点 −406）

---

## 一、结论（一句话）

**945 稳态**：`index.json` **3,129,508 bytes**，**与 12-13 / 12-14 / 12-15 / 12-16 逐字节相同**
（**连续第 5 轮**）⇒ **上游零变更**；**网络抓取 = 0**、**md 重写 = 0**。
标准验证序列**全绿**；e2e **12/12 全 200**；全程**零 proxy restart**。
本轮另**移植**姊妹库新守卫（第 6 类损坏：大规模删除）并**修掉一个移植缺陷**。

---

## 二、爬取结果

| 项 | 值 |
|---|---|
| 发现页面 | **945**（990 个 hash） |
| 抓取成功 | **945 / 945** |
| 网络抓取（`✓` 行） | **0** ⇒ 全缓存命中 ⇒ 上游不可能变 |
| `raw/` 最新 mtime | **2026-12-11 11:01**（非今天）⇒ 佐证零抓取 |
| `md/` 今日重写文件数 | **0** |
| `index.json` | **945 entries / 3,129,508 bytes**（mtime 2026-12-17 11:05:58） |
| locale 分布 | zh=589 / en=178 / kr=178 |
| 耗时 | **5:05**（0 抓取，常态区间） |
| `md/` 文件总数 | 2078（1900 locale 前缀 + 178 无前缀死缓存） |

### 上游零变更的三重判据（全部成立）

1. **docs 数持平 + 字节数完全相同**（3,129,508 == 12-16）⇒ 真稳态，逐字节一致；
2. **爬取日志 `✓` 行数 = 0** ⇒ 零网络请求；
3. **`raw/` 最新 mtime 停在 12-11**（非今天）⇒ 上游没有任何页面被重新抓取。

⇒ 判定为**真稳态**，无需 `diagnose_byte_change.py`（那是「字节数不同」时才用的）。

---

## 三、标准验证序列（全绿）

| # | 检查 | 结果 | exit |
|---|---|---|---|
| 0 | `check_round_recovery.py` | **检出 3 处未入库**（见 §五） | 1（预期） |
| 0.5 | `measure_skill_md_chars.py` | 98,666 / 余量 1,334 ✅ | 0 |
| 1 | `check_crawl_state.py` | **IDENTICAL**（945 / 3,129,508） | 0 |
| 2 | `check_index_hygiene.py` | 零宽 0 / 空标题 0 / 幻影 token 0 / 旧 API 可达 0 | 0 |
| 2b | `check_duplicate_blocks.py` + 回归 | 全部 OK；回归 **REGRESSION_OK 4/4** | 0 |
| **2c** | **`check_mass_deletion.py` + `check_skill_md_integrity.py`**（本轮新增，见 §六） | PASS；四问全过 | 0 |
| 3 | `check_retrieval_chain.py` | 静默降级 **0**；短正文 4（姊妹库 4 个一行伺服报警占位页） | 0 |
| 4 | `check_proxy_health.py` | inexbot-open **945** / inexbot **565**，均 `loaded=True` | 0 |
| 5 | `check_e2e_request.py` | **12/12 全 200**（见 §四） | 0 |
| 6 | `check_proxy_env.py --units` | 5 变量 × (线上进程 + `/etc` unit + repo unit) sha12 逐项一致 | 0 |
| 6b | `check_url_to_index_key.py` | 全部条目可反查，**无 800 字降级** | 0 |
| 6c | `check_citation_links.py` | **60/60 全 200**，0×404 | 0 |
| 6d | `check_url_forms.py --sample 40` | 两库均 **DUAL** ⇒ **不改代码**，保留兼容层 | 0 |
| 6e | `check_snapshot_index_coverage.py` + 回归 | 覆盖 **70/70**；回归 REGRESSION_OK | 0 |
| 7 | `check_proxy_staleness.py` | live == HEAD `b9def11` ⇒ **不需要 restart** | 0 |
| 8 | `check_reload_timer.py` | 定时器 tid=2339103；内存/磁盘 **945 == 945**；下次重载 **15:24:24** | 0 |
| — | `check_token_consistency.py` | 两库 token 级不一致 **0** | 0 |
| — | `check_md_reachability.py` | inexbot-open **945/945**、inexbot **565/565** 可达 | 0 |
| — | `check_heading_dups.py` | worktree 63 = HEAD 63，**new = 0** | 0 |
| — | journal 5xx 切片（按 live PID） | **0×500 / 0×502 / 0×503**（3066 行） | — |

---

## 四、e2e 端到端探针（12/12 全 200）

- **编排**：按「探针放轮次最开始」的铁律，**第 0 步之后立刻后台起跑**，
  与其余离线检查**并行** ⇒ 跑完别的检查时它也差不多跑完（12 次 ≈ 12 分钟）。
- **结果**：**12/12 全 200**，**0×502 / 0×500 / 0×000**。
- 耗时区间 **36.6 – 112.9s**，**最慢 112.9s 远低于 proxy 上游 timeout（1800s）**
  ⇒ 正常长尾，**未触发** timeout 类故障。
- 日志：`/tmp/e2e-open-2026-12-17.log`（**带 KB 名后缀** ⇒ 不与姊妹库的
  `/tmp/e2e-inexbot-2026-12-17.log` 互相覆盖）。

---

## 五、⭐ 上轮未入库工作的处置（第 0 步检出 3 处）

`check_round_recovery.py` → **exit 1**，检出：

```
 M SKILL.md
 M references/shared-file-sync-integrity.md
 M scripts/measure_skill_md_chars.py
```

⚠️ 上轮 `Last run` = **`ok`**（**根本没被打断**）⇒ **再次印证 §陷阱 44**
（「`ok`」不代表已入库，**只有 `git status` 能定性」）。

**处置（逐条读 diff 判定内容有效性，不重写）**：

| 文件 | 性质 | 判定与处置 |
|---|---|---|
| `references/shared-file-sync-integrity.md` | 新增 **§二之二**（姊妹的改动是「合法收敛版」而非孤儿）+ **§二之三**（姊妹带来本库没有的新脚本 ⇒ 移植路径） | **内容有效**：§二之二的**四条判据逐条实测全部成立**（姊妹工作树 sha1 == 姊妹 HEAD sha1 == `f0740c0e2dd1`；我方工作树 sha1 **也** == `f0740c0e2dd1` ⇒ 完整版；`grep` 确认特征串在姊妹仓库存在；行数 3643 / 62 sections / 153 sub-headings 正常）⇒ **照常采纳** |
| `scripts/measure_skill_md_chars.py` | 被重写成更简洁版本，**但丢掉了 `--repo` 参数** | **接受重写**（`--repo` 在本库**无任何调用点**：`grep -rn "measure_skill_md_chars.py --repo"` = 空；SKILL.md 与 6 份 references 都只用默认路径）⇒ **实跑确认**：exit 0 / 输出正确 / 余量读数准确 ⇒ 逻辑等价 |
| `SKILL.md` | 指针更新（补上 §二之二 / §二之三 的子标题） | **有效**，随本轮一并 commit |

⇒ **三处全部实跑验证后 `git add -A` + commit**（含本轮新增物）。

---

## 六、⭐⭐ 本轮的主要发现：第 6 类损坏的守卫 + 一个**移植缺陷**

### 6.1 姊妹库新守卫（第 6 类损坏 = 大规模删除）

姊妹库 12-17 commit `a0d758c` 新增：

- `scripts/check_mass_deletion.py` —— 判据是**diff 的规模**（删除行数 ≥ 200
  且删除占比 ≥ 10%）＋ **单位量收缩**（`## 陷阱 N` 计数 / 行数 vs HEAD）；
- `scripts/test_check_mass_deletion.py` —— 5 样本回归。

**为什么本库必须移植**：12-15 那轮「追加一条陷阱」被写成「重写整个文件」
（`40 insertions / 3,471 deletions`），**陷阱 2–60 的全部正文一次性消失**，
而**前面所有守卫全绿**（文件还在 / Markdown 合法 / section 自洽 / 重复≠缺失 /
快照索引行一个没少）⇒ 只有**规模**能抓到。

**移植三步（§陷阱 46 纪律）**：

| 步骤 | 结果 |
|---|---|
| ① 判定 KB 无关性 | 脚本只吃 `--kb` / `--target` 参数 + 读 `~/.hermes/kb/<name>/index.json` ⇒ **无 KB 专属硬编码** ⇒ 可直接 cp |
| ② **移植后立刻跑一遍** | `test_check_mass_deletion.py` → **REGRESSION_OK 5/5**（完好 / 大规模删除 / trap 计数缩水 / 无改动 / baseline 模式缩水）；跑本库真实文件 → **PASS**（62 traps / 3644 行，+0/−0） |
| ③ sha1 双向核对 | 两库 `8fce97759ce8`（guard）/ `5ba0c906e2c5`（regression）**一致** |

### 6.2 ⚠️⚠️ 移植后当场发现的**可移植性缺陷**（不跑一次就发现不了）

`check_skill_md_integrity.py`（姊妹库「四问」守卫，规则 8 的正文引用到它）
里有一行**硬编码**：

```python
SISTER_SKILL_DIR = Path.home() / ".hermes/skills/productivity/inexbot-open-knowledge-base"
```

⇒ 在姊妹库里，`SISTER_SKILL_DIR` **恰好就是本库** ⇒ 它跑本库时**看不出问题**；
但**移植到本库后**，「姊妹目录」解析成**它自己** ⇒
**3 个合法的姊妹交叉引用**（`proxy-runtime-freshness.md` /
`proxy-slug-contract-break.md` / `vitepress-v2-alpha-migration.md`，**都确实存在于姊妹库**）
被误报「不存在」⇒ **在完好的仓库上 exit 1（假红）**。

⇒ **本库已修**（不改姊妹库那份，避免替它提交）：

```python
_SIBLING_SKILL_DIRS = (inexbot-knowledge-base, inexbot-open-knowledge-base)

def sister_dirs_for(skill_dir):
    """Every sibling KB dir except the one being checked."""
    ...
```

⇒ **修后双向实测**：本库 exit 0（37 个引用全在）；用**本库的**脚本查**姊妹库**也 exit 0（34 个引用全在）
⇒ 回归 `test_skill_md_integrity.py` 仍 **REGRESSION_OK**（case1 exit 0 / case2 exit 1）。

> ⭐ **元教训**：「姊妹的成品 ≠ 可用的成品」—— 姊妹 12-17 才固化这脚本，
> **移植后不立刻跑一次，这个缺陷会连同脚本一起潜伏**，且表现为「守卫在完好文件上报错」
> ⇒ **假红比假绿更危险**（§陷阱 62）。

### 6.3 `batch-rewrite-safety.md` 补齐（本库此前缺 4 条规则）

该文件头部声明「与姊妹库**内容同步**」，但本库那份**只有 4 条规则 / 194 行**，
姊妹库那份已是 **8 条规则 / 478 行**（多出规则 **0 / 4 / 5 / 6 / 7 / 8**）。

⇒ **本轮同步**（先按规则 0 备份旧版到 `/tmp/batch-rewrite-safety-open-20261217.bak`）：

- 同步后两库 diff **只剩「姊妹同源」那一行**（本库指向 `inexbot-knowledge-base/…`，
  姊妹指向 `inexbot-open-knowledge-base/…` ⇒ **互为对偶，正确** ⇒ **不统一**，
  见 `references/sibling-perspective-anchor-drift.md` §四）；
- ⚠️ **锚点漂移已知**（姊妹视角）：该文件称自己是「SKILL.md §0.20 / §0.22 的展开版」，
  而**本库 SKILL.md 的 `§0.` 编号体系不存在** ⇒ 按既定处置「**保留，但别照着改**」；
- 同步进来的脚本引用全部核对：`check_mass_deletion.py` / `test_check_mass_deletion.py` /
  `check_skill_md_integrity.py` / `check_snapshot_index_coverage.py` /
  `references/upstream-url-form-drift.md` / `references/shared-proxy-service-pitfalls.md`
  ⇒ **本库全部存在**（`check_skill_md_integrity.py` 是本轮一并移植的）。

---

## 七、⭐ 本轮的无 restart 判据（全绿 ⇒ 零 restart）

| 判据 | 观测 | 结论 |
|---|---|---|
| 内容变了吗 | index.json 与 12-16 **逐字节相同** | **不需要**为内容 restart |
| 内存 vs 磁盘 | 945 == 945（两库皆然） | 已重载，链是活的 |
| 下次自动重载 | **15:24:24**（约 2 小时后） | 正常重载窗口 |
| 代码陈旧吗 | `check_proxy_staleness.py` exit 0（live == HEAD `b9def11`） | **不需要**为部署 restart |
| 环境变量到位吗 | `check_proxy_env.py --units` exit 0（5 变量 × 3 处 sha12 逐项一致） | **不需要**为配置 restart |

⇒ **全程零 proxy restart** ⇒ 与姊妹库同窗口并发的 crawler + 探针**互不打断**。

---

## 八、SKILL.md 字符预算治理（第 0.5 步 + 本轮压点）

| 阶段 | 字符数 | 余量 |
|---|---|---|
| 开局（继承 12-16 后） | 98,360 | 1,640 |
| 写入「第 2c 步」守卫段 | 98,941 | 1,059 |
| 压点 #1（VitePress v2 段 → 指针式压缩） | 98,704 | 1,296 |
| 压点 #2（policy 拦截清单行） | 98,666 | 1,334 |
| 写入本轮快照指针 + 索引行 | **98,829** | **1,171** ✅ |

⇒ 压点遵循治理文档的**三道保险**（匹配不到就 abort / utf-8 自证 / 原子写）。
⚠️ 压点 #2 **首次执行时 abort**（`old` 字符串漏了行尾的 `<脚本路径>`）
⇒ **abort 优于写坏**（脚本按设计不写盘）⇒ 核对真实行内容后重跑一次通过。

⇒ **压缩后核验三项全过**：标题计数 63 == HEAD 63（new = 0）/ 代码围栏 **118**（偶数）/ 四问完整性 PASS。

---

## 九、本轮产出物

| 文件 | 性质 | 状态 |
|---|---|---|
| `scripts/check_mass_deletion.py` | **从姊妹库移植**的新守卫（第 6 类损坏） | ✅ 已实跑 REGRESSION_OK 5/5 |
| `scripts/test_check_mass_deletion.py` | 5 样本回归 | ✅ 已实跑 |
| `scripts/check_skill_md_integrity.py` | **从姊妹库移植**的四问守卫 + **修掉 `SISTER_SKILL_DIR` 硬编码** | ✅ 已实跑 + 双向实测 |
| `scripts/test_skill_md_integrity.py` | 2 样本回归 | ✅ 已实跑 REGRESSION_OK |
| `references/batch-rewrite-safety.md` | 与姊妹库同步（补齐规则 0/4/5/6/7/8） | ✅ |
| `references/shared-file-sync-integrity.md` | 上轮遗留（§二之二 / §二之三），判据逐条实测 | ✅ 本轮入库 |
| `scripts/measure_skill_md_chars.py` | 上轮遗留的重写版（去 `--repo`，本库无调用点） | ✅ 本轮入库 |
| `SKILL.md` | 新增「第 2c 步：大规模删除检测 + 四问完整性」 | ✅ |
| `references/crawl-state-2026-12-17.md` | 本快照 | ✅ |
| `references/crawl-state-index.md` | 索引行（12-17 行） | ✅ |

---

## 十、遗留

- **无未入库工作**（`git status --short` 空 + `git ls-files --others --exclude-standard` 空）。
- **无待部署补丁**（proxy 代码未改 ⇒ 无需 restart；unit 未改 ⇒ 无需 daemon-reload）。
- SKILL.md 余量 **1,334**（> 1,000 红线），下轮仍需增量瘦身。
- 姊妹库的 `check_skill_md_integrity.py` **仍带 `SISTER_SKILL_DIR` 硬编码** ⇒
  **那是它自己 cron 的职责**，本 skill **不替它提交**（已在 §6.2 记录，姊妹同步时可直接采纳本库的 `sister_dirs_for()` 修法）。
- 姊妹库 `batch-rewrite-safety.md` 的「§0.x」锚点对本库**不成立**（已知锚点漂移，保留不改）。
