# Proposal

## Why

[最初的设计示例](../../../docs/design.md)用自由文本描述依赖，无法可靠检查错号和循环。方案 C 需要一套既便于人读写、又能被程序识别的最小格式。

## What Changes

- 用一个项目级 `openspec/roadmap.md` 表达阶段优先级、共同决策和有稳定编号的候选 Change。
- 依赖只引用 Change 编号；收尾记录结论和证据，不保存任务计数。
- 以本项目 M0 和一个独立样例说明目标变化、关闭和归档。

## Capabilities

### New Capabilities

- `roadmap-format`: 阶段、Change、依赖和收尾结果的 Markdown 契约。

### Modified Capabilities

无。

## Impact

更新项目文档和示例，为后续 CLI 与 Skill 提供统一输入。保留原生 OpenSpec 目录和规格语义。
