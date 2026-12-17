# Spec Delta

## Purpose

项目长期维护一份 Roadmap。每个 Initiative（阶段）代表一个业务里程碑，包含具体需求对应的 Change。阶段收尾后仍保留原编号、决策和验收依据，供后续里程碑引用。

## ADDED Requirements

### Requirement: 阶段和优先级

项目 SHALL 使用 UTF-8 的 `openspec/roadmap.md`。阶段以 `## M0: 阶段名` 声明，首项 Change 前恰有一行 `- Priority: P0` 至 `P3`，P0 最优先。阶段号从零起，不补零、不要求连续。目标、共同决策和完成条件用正文说明。

#### Scenario: 排序不改变引用
- **WHEN** 作者把 M3 移到 M0 之前，或改变 M3 的优先级
- **THEN** 两轮及各自 Change 的编号保持不变

### Requirement: Change 关联与依赖

每个条目 SHALL 采用 `### M0.1: change-name`，前缀匹配阶段，序号从 1 起且不补零。名称以小写字母开头，使用小写字母、数字和段间连字符。可选单行 `- Depends on: M0.2, M1.1` 表示所有所列前置均须满足；无依赖时省略。条目可先于实际 Change 存在。

#### Scenario: 跨阶段和向前引用
- **WHEN** M0.1 依赖文档后面才声明的 M1.1
- **THEN** 该引用按完整编号解析，不要求文件顺序与执行顺序相同

#### Scenario: 说明文字不产生依赖
- **WHEN** 正文提及另一个编号，或者围栏代码块中包含示例标题及字段
- **THEN** 示例与正文均不新增条目或依赖边

### Requirement: 阶段收尾和变更结论

阶段 SHALL 以可选的 `- Closed: 非空说明` 表示关闭，写在首项 Change 前。关闭只停止排期，允许已关闭阶段继续留在主文件。Change 的可选单行 `- Outcome: passed` 记录已有验收结论，其他合法值是 `failed`、`stopped`、`superseded`。缺省表示未知。阶段结论与 Change 结论互不替代。

#### Scenario: 原目标被新目标替代
- **WHEN** M0 终止，M1 采用不同目标
- **THEN** 保留 M0 原编号、关闭原因和遗留去向，在 M1 使用新编号；M0 的未完成项不会因阶段关闭变为成功

### Requirement: 人工独立归档里程碑

里程碑归档 MUST 由维护者手动完成。维护者可将已关闭的完整阶段小节从主文件移至 `openspec/roadmaps/archive/`。该目录可省略；其下每个 `.md` 文件 SHALL 只含一个已关闭阶段，文件名与原编号相符，如 `M0.md`。主文件 `openspec/roadmap.md` 始终保留。

#### Scenario: 归档最后一个里程碑
- **WHEN** 维护者把带 `Closed` 的 M0 小节移入 `openspec/roadmaps/archive/M0.md`，主文件仅剩标题
- **THEN** 计划仍然有效，历史条目可查，当前无可排期的里程碑；下一轮在主文件使用新编号
