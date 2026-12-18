# 2026-12-17 一轮的三条可复用教训（摘要）

> 本文件是 `references/shared-file-sync-integrity.md` §二之四 与
> `references/git-push-transport-recovery.md` §七 的**索引摘要** ——
> 完整判据、命令与实测数据在那两处，此处只留「一行结论 + 指路」。

| # | 教训 | 完整出处 |
|---|---|---|
| 1 | **移植的脚本自身带硬编码路径** ⇒ 在新库里「姊妹」解析成**自己** ⇒ 假红 ⇒ 移植要加**第 ④ 步**（扫写死路径 + 在被移植那侧跑一次 + 双向验证） | `shared-file-sync-integrity.md` §二之四 |
| 2 | **push 撞上 60 秒前台工具上限** ⇒ `exit 124` + 输出全空 ⇒ **不是传输层失败，是工具掐死的** ⇒ 优先 SSH（5 秒内）否则后台跑 | `git-push-transport-recovery.md` §七 |
| 3 | **「可移植」有两种含义**：「无 KB 专属硬编码」≠「不写死任何一侧的路径」⇒ **两个判据都要查** | `shared-file-sync-integrity.md` §二之四 §通则 |

## 本轮实测数据（供比对）

| 项 | 值 |
|---|---|
| 爬取 | 945/945，**网络抓取 0**，index.json **3,129,508 bytes**（连续第 5 轮逐字节相同） |
| e2e | **12/12 全 200**（36.6–112.9s，0×502/0×500/0×000） |
| commit | `a6beefa`（11 文件，+1454/−56，含全部 5 个新增文件） |
| push | **被 60s clamp 掐断**（exit 124）⇒ **远端未核验** ⇒ 下一轮只补 push，不重写内容 |
| SKILL.md 字符 | 98,829 / 余量 1,171（写本条前） |

## 移植缺陷的最小复现（供回归造样本）

```python
# 缺陷形态（姊妹库原样）：姊妹目录写死
SISTER_SKILL_DIR = Path.home() / ".hermes/skills/productivity/inexbot-open-knowledge-base"

# 症状：在 inexbot-open 库里跑 →「姊妹」= 它自己
#   ⇒ 3 个合法的姊妹交叉引用被误报「不存在」⇒ exit 1（假红）

# 修法：按被检目录推导
def sister_dirs_for(skill_dir):
    target = Path(skill_dir).resolve()
    return [d for d in _SIBLING_SKILL_DIRS if d.resolve() != target]
```

⇒ **回归样本造法**：造一个「只存在于姊妹库」的 reference 文件 ⇒
在姊妹目录跑应 exit 0、在被检目录跑也应 exit 0（**不得**报「不存在」）。
