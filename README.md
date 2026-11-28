# auto-sync-push · 自动同步上传

一个 Agent Skill：**改完项目自动同步、提交、上传**。

给 AI 编码代理用的一条硬约束——任何改动都不许停在「代码写完了」这一步，必须走完三步：真实实现并验证 → 对照规范自检 → 同步所有派生文件与多平台副本，然后 commit + push。

## 它解决什么问题

AI 改完代码就说「已完成」，但实际情况常常是：

- 同一个技能在 `~/.workbuddy/skills`、`~/.agents/skills`、`~/.claude/skills` 有三份副本，只改了一份，另两份悄悄过时；
- 代码改了，README / CHANGELOG / 版本号没跟着动；
- 改动只在本地，忘了 commit，或者 commit 了没 push；
- 目录根本不在 git 仓库里，却报告「已推送」——**这是本技能最初的真实失败案例**，现已写进排障手册。

## 三步工作流

| 步骤 | 要求 |
| --- | --- |
| ① 完成改善 | 真实实现，Bug 先复现再修，改动后真实运行验证并留下证据；不用「建议」代替实现 |
| ② 对照规范自检 | Skill 项目按四套外部规范；其他项目按项目自身约定（AGENTS.md、测试/lint/构建、文档一致性） |
| ③ 同步并上传 | 按四类对照表列全受影响文件；`git rev-parse` 检测仓库后决定 commit/push，不在仓库必须显式报告 |

收尾强制四项汇报：改了什么 / 怎么验证的 / 同步了哪些文件与平台 / 提交号与推送状态。

工作流之外还有三条硬原则，写在 `SKILL.md` 开头：不许只做第一步就汇报、不许给假状态、不许无声跳过。

## 安装

### 方式一：脚本（推荐）

```bash
git clone https://github.com/lzitong01-wq/auto-sync-push.git
cd auto-sync-push
python scripts/install.py            # 同步到全部三个平台
python scripts/install.py --dry-run  # 预演，不写盘
python scripts/install.py --platform workbuddy   # 只装一个平台
```

### 方式二：手动复制

把 `SKILL.md`、`references/`、`scripts/` 复制到目标目录（目录名必须是 `auto-sync-push`）：

| 平台 | 安装路径 |
| --- | --- |
| WorkBuddy | `~/.workbuddy/skills/auto-sync-push/` |
| Codex | `~/.agents/skills/auto-sync-push/` |
| Claude Code | `~/.claude/skills/auto-sync-push/` |

`README.md`、`CHANGELOG.md`、`LICENSE`、`.gitignore` 属于仓库资料，不需要装进技能目录。

## 目录结构

```
auto-sync-push/
├── SKILL.md                 # 技能主文件（三步流程 + 汇报格式 + 触发条件）
├── references/
│   ├── standards.md         # 四套外部规范 + 四类文件对照表 + 自检清单 + 排障手册
│   └── examples.md          # 三类真实交付样板（含「未上传」的正确写法）
├── scripts/
│   └── install.py           # 同步到本机各平台（含 md5 校验、--dry-run）
├── README.md
├── CHANGELOG.md
└── LICENSE
```

## 触发方式

对 AI 说这些都会触发：

- 「改一下这个」「修复」「优化」「落地这几条」
- 「改完同步上传」「跑一下自动同步上传」

不触发：纯提问、讨论方案、只读查询、一次性临时产物。

## 设计取舍

- **为什么 `name` 不用中文**：Agent Skills 规范要求 `name` 与目录名匹配 `^[a-z0-9-]+$`，中文目录名会导致技能加载失败。中文名写在标题和 description 关键词里，兼顾可读性与规范。
- **为什么强制显式报告「未上传」**：静默跳过会让用户以为已备份，实际只有本机一份。宁可报告难看，也不能给假状态。
- **为什么只做「观察到的失败」驱动的改进**：沿用 mattpocock/skills 的迭代原则，不加臆想中的功能。

## License

MIT，见 [LICENSE](LICENSE)。
