# Spec Delta

## Purpose

使项目负责人、Agent 和自动化流程可在不修改项目文件的前提下，发现计划格式及跨阶段依赖错误，并从诊断中定位原文及需要处理的前置条件。

## ADDED Requirements

### Requirement: 只读校验入口

`roadmap validate` SHALL 默认读取当前项目根目录的 `openspec/roadmap.md`，支持 `--root PATH`。无错误时退出 0，格式或依赖错误退出 1，计划文件缺失、不可读或无法解码时退出 2。不得修改计划或 OpenSpec 文件。

#### Scenario: 机器可读错误
- **WHEN** 使用 `--json` 检查一个有重复编号的计划
- **THEN** 标准输出只有一个 JSON 对象，`issues` 指明 `severity`、从 1 起的 `line` 与 `message`，能定位冲突编号和计划文件；人读模式表达同一错误

#### Scenario: 无法访问外部工具
- **WHEN** 本地无法执行 OpenSpec，但计划文件可读
- **THEN** 静态校验照常执行，提示外部关联未核实，不把所有候选判作错误

### Requirement: 拒绝歧义和非法声明

校验器 SHALL 检查阶段编号、Change 编号及关联名称在文件中唯一，检查标题与保留字段的格式、归属、必填性和重复声明。空计划、非法优先级、未知结论和错误依赖声明均为错误。

#### Scenario: 不允许成果级依赖
- **WHEN** `Depends on` 使用 `M0.1/report`、重复编号、尾随逗号，或者误写为 `Depend on`
- **THEN** 报告错误及行号，不将该条目解释成无依赖

### Requirement: 检查全图

校验器 SHALL 拒绝引用不存在的编号、自引用和跨任意数量阶段的环。已声明但尚未创建 OpenSpec Change 的候选是有效节点。

#### Scenario: 跨阶段回路
- **WHEN** M0.1 依赖 M1.1，而 M1.1 又依赖 M0.1
- **THEN** 诊断列出回路中的相关编号，退出 1

#### Scenario: 有效引用但需改道
- **WHEN** 前置项为 `failed`、`stopped`、`superseded`，或可核对的活动 Change 未被计划关联
- **THEN** 报告相应警告；若无其他错误仍退出 0，警告不等于允许执行下游
