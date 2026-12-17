# Spec Delta

## Purpose

用一份可读、可版本控制的 Markdown 文档组织多轮 Initiative，给人和工具提供共同的编号、依赖和阶段收尾语义，同时让项目保留原有的需求与验收资料。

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

阶段 SHALL 以可选的 `- Closed: 非空说明` 表示关闭，写在首项 Change 前，可连同原编号移入文档的归档区。Change 的可选单行 `- Outcome: passed` 记录已有验收结论，其他合法值是 `failed`、`stopped`、`superseded`。缺省表示未知。阶段结论与 Change 结论互不替代。

#### Scenario: 原目标被新目标替代
- **WHEN** M0 终止，M1 采用不同目标
- **THEN** 保留 M0 原编号、关闭原因和遗留去向，在 M1 使用新编号；M0 的未完成项不会因阶段关闭变为成功
