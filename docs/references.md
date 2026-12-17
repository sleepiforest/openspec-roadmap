# 上游参考与证据边界

核对日期：2026-12-17。以下是公开讨论的摘要，不包含业务资料。

## 上游讨论和提案

### Blueprint：需求到多个 change

- 原文：[Discussion #1088](https://github.com/Fission-AI/OpenSpec/discussions/1088)。
- 主张：以可选的 blueprint 跟踪需求拆分、依赖与进度；用 LLM 辅助拆分和推荐下一项，并检测或同步状态漂移。
- 状态：Ideas 分类的社区讨论，作者称已有本地实现；页面显示零回复。不是已被上游采纳或发布的证明。
- 影响：可参考独立于既有 change 生命周期的轻量跟踪，但人工确认与状态漂移仍须处理；文中的 `blueprint` 命令是提议。

### Roadmap 到 change 的映射

- 原文：[Issue #889](https://github.com/Fission-AI/OpenSpec/issues/889)。
- 主张：让路线图条目与 change 有轻量、可追踪的双向映射，并支持看板式进度。
- 状态：当前开放，标有 `design-review`、`future-roadmap`；曾关闭后重新开放，无里程碑或关联开发分支。
- 影响：贡献者认为长期可考虑轻量支持，短期可借助现有项目管理工具，并提醒避免膨胀成项目管理工具；这不是交付承诺。

### Initiative：共同规划多个 change

- 原文：[Issue #2440](https://github.com/Fission-AI/OpenSpec/issues/2440)。
- 主张：用可选 initiative 页面关联多项 change、共享决策和完成条件，由状态推导进度；拆分建议由用户决定，依赖违规只警告。
- 状态：开放、已指派，正文明确暂停，等待 [#2341](https://github.com/Fission-AI/OpenSpec/issues/2341) 简化 explore 和 propose；页面无关联开发分支。
- 影响：提案涉及 skill、命令及需求与规格的关联；主规格可能不完整仍待决定。示例 `status --initiative` 和 initiative skill 均为提案，不是本地命令证据。

## 本地 OpenSpec 2.3.0：已核实与未证明

- 本地 `openspec --version` 为 `2.3.0`；`openspec list --help` 显示 `--all` 包含活跃及已归档 change，`--json` 输出机器可读 JSON。
- `openspec status --help` 显示 `--change <id>` 查看某个 change 的 artifact 完成状态，也支持 `--json`；`status --all` 针对所有活跃 change。
- 在一个已有项目只读实测：`list --all --json` 同时返回活动项和带日期前缀的归档项，包含 `archived`、`completedTasks`、`totalTasks`。同一活动项的 `status --change` 返回 `isPlanningComplete: true` 和 `isComplete: true`，任务却只勾选了 13/14。**规划产物齐备不代表实施完成，更不代表业务目标达成。** 未验证其他版本和异常输出。
- #1088 和 #2440 的命令、目录与自动同步均属各自设计提案；不能因上游讨论或本地帮助文本而认定它们已在 2.3.0 实现。
