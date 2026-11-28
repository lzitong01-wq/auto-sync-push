# Changelog

本文件记录本技能的所有重要变更。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-11-28

首个公开版本，仓库化整理。

### 新增

- `scripts/install.py`：一键同步到本机各平台，支持 `--dry-run`、`--platform`、`--list`、`--create-missing`；安装采用「临时目录 → 校验 → 替换」流程，校验失败自动回滚，不留半套文件。
- `README.md`：说明用途、三步工作流、安装方式、目录结构与设计取舍。
- `CHANGELOG.md`、`LICENSE`（MIT）、`.gitignore`。
- `references/standards.md` 第八节排障手册：覆盖「不在 git 仓库 / 无远端 / push 被拒 / 有未跟踪文件」四种实际场景。

### 变更

- `SKILL.md` 精简：第三步的四类文件对照表移出正文，改为指向 `references/standards.md` 第六节，正文由 63 行降至 60 行以内，符合「细节外置」原则。
- `SKILL.md` 新增「安装与更新」一节，指向 `scripts/install.py`。
- 规范文件明确标注：第一～五节仅用于 Skill 项目，第六～八节通用。
- 规范文件补充：`name` 与目录名不得使用中文（`^[a-z0-9-]+$`）。

### 修复

- 修正「无条件执行 git push」的缺陷：原流程在目录不属于任何 git 仓库时仍要求推送，实际无法执行且容易误报成功。现改为先 `git rev-parse` 检测，不在仓库必须显式报告「未上传」。

## 历史沿革（内部版本，未单独发版）

- **2026-10-24** 加入中文名「自动同步上传」，写入标题与 description 关键词。
- **2026-10-24** 由 `change-workflow` 重命名为 `auto-sync-push`，三平台目录同步更名。
- **2026-10-24** 适用范围从「仅 Skill 项目」扩大为「任何持续维护的项目」（网站、脚本、文档、数据项目）。
- **更早** 初版 `change-workflow`，仅适用于 Skill 项目的三步交付流程。
