# 外部规范整理（变更交付的对照标准）

本文件整理自四套来源：skill-creator（WorkBuddy 官方指南）、Agent-Reach（高星实践）、mattpocock/skills、anthropics/skills（官方仓库），以及 Agent Skills 开放标准基础。

- **第一～五节**：仅用于 Skill 项目的规范自检（第二步）；非 skill 项目跳过。
- **第六～八节**：通用，所有项目的第三步（同步与上传）都按此执行。

## 一、Agent Skills 开放标准（基础）

- **结构**：一个目录 + `SKILL.md`（必需）+ `scripts/` · `references/` · `assets/`（按需）；
- **frontmatter**：`name`（1-64 字符，匹配 `^[a-z0-9-]+$`，须与目录名一致）；`description`（1-1024 字符，写清「做什么 + 何时用」）；
- **渐进披露三层**：metadata（约 100 词，常驻上下文）→ SKILL.md 正文（建议 <5k 词）→ 资源文件按需加载；
- **写作**：祈使句 / 无人称；细节外置到 references；确定性工作交给 scripts。

> `name` 与目录名**不能使用中文**，否则技能无法被加载。中文名只能写在标题与 description 关键词中。

## 二、skill-creator（WorkBuddy 官方指南）要点

- frontmatter 必须包含 `agent_created: true`（便于后续用 skill_manage 修改）；
- 资源三分法：`scripts/`（重复编写的确定性代码）、`references/`（按需加载的文档）、`assets/`（输出用资源）；
- 迭代工作流：用真实任务 → 记录卡点 → 改 SKILL.md 或资源 → 再测；
- 打包：先校验（frontmatter / 命名 / 结构）再打包。

## 三、Agent-Reach（高星实践）要点

- **description**：`MUST USE when` + 大量口语触发词 + `NOT FOR` 排除项 + 关键词行；
- **SKILL.md 结构**：常驻规则（全程适用）→ 路由表（意图 → references 分类文档）→ 零配置快速命令 → 工作区规则；
- **自诊断**：独立的 `doctor` 命令 + `--json` 输出（供 agent 解析）；
- **工程化文件**：`llms.txt`、`CHANGELOG`、`SECURITY`、`tests/`、版本更新提醒。

## 四、mattpocock/skills 要点

- SKILL.md 极简（约 60 行），细节放同级文档与兄弟 skill；
- **迭代标准：只接受「观察到的失败」**——描述真实会话中发生了什么、预期什么；拒绝假设性改进；
- `.claude-plugin/`（plugin.json + marketplace.json）支持插件式安装；
- CHANGELOG 持续维护，版本可追溯。

## 五、anthropics/skills（官方仓库）要点

- 仓库组织：`skills/`（分类） + `.claude-plugin/` + `spec/` + `template/`；
- 官方示例模式：脚本承担确定性逻辑，指令与工具分离；
- LICENSE 与第三方声明完整。

## 六、四类文件对照表（第三步使用 · 通用）

| 类别 | 具体文件 | 触发条件 |
| --- | --- | --- |
| ① 行为文件 | 源码 / 配置；Skill 项目为 SKILL.md / references/ / scripts/ | 逻辑、流程、行为改动 |
| ② 说明文件 | README / llms.txt / MCP_INTEGRATION / 接口文档 | 功能、用法、参数变化 |
| ③ 元数据 | CHANGELOG / 版本号（plugin.json、package.json 等）/ dist 包、zip | 每次实质改动 |
| ④ 多副本与核验材料 | 同一 skill 在 `~/.workbuddy/skills`、`~/.agents/skills`、`~/.claude/skills` 的拷贝；项目内多处同名文件；workbuddy.md（对话记录导出） | 存在多副本 / 开发对话有新增 |

## 七、改动后自检清单（每次过一遍）

- [ ] 改动已真实实现，且有实测证据（命令输出 / 测试 / 对比）
- [ ] 四类文件是否全部对照、受影响者已更新（含多平台副本）
- [ ] 版本号 / CHANGELOG 已更新
- [ ] 安装包（zip）重打包（skill 项目）
- [ ] `git -C <项目根> rev-parse --show-toplevel` 已执行，仓库状态明确
- [ ] git 提交推送成功（提示词：改了什么 + 验证方式）；**不在仓库则已显式报告，未静默跳过**
- [ ] 核验材料（对话导出）已重新生成（如适用）

Skill 项目追加：

- [ ] description 是否仍覆盖「做什么 / 何时用 / 反例」
- [ ] SKILL.md 是否仍精简（细节已外置）
- [ ] 是否需要补 references / 测试 / 脚本

## 八、上传环节排障手册

| 症状 | 判定命令 | 处理 |
| --- | --- | --- |
| 目录不在 git 仓库（**已实际发生于 `~/.workbuddy/skills` 等三个技能目录**） | `git -C <路径> rev-parse --show-toplevel` 返回 fatal | 不得假装已推送。汇报中标明「未上传：不在 git 仓库」，并给选项：`git init` + 提交 / 用户提供远端 / 仅本机同步 |
| 有仓库但无远端 | `git remote -v` 为空 | 询问远端地址，或仅本地 commit 并说明 |
| push 被拒（凭证 / 网络） | `git push` 报错 | 按既有方案（凭据助手 / token）处理后重试一次；仍失败则写明失败点、已完成步骤与待办 |
| 工作区有未跟踪文件 | `git status --short` | 确认无敏感文件后再 `git add`，避免误提交密钥 / 大文件 |
