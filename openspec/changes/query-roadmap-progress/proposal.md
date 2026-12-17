# Proposal

## Why

OpenSpec 可以列出任务进度，但规划齐备、任务勾完和阶段达成不是一回事。需要从当前项目得到可解释的下一步建议，尤其不能让失败的实验自动解锁下游。

## What Changes

- 增加 `roadmap status` 和 `roadmap next`，提供终端及 JSON 视图。
- 关联活动及归档记录与计划中的名称，按实际前置结果、阶段优先级和稳定顺序推荐。
- 证据缺失或冲突时说明原因，不给出缺乏依据的推荐。

## Capabilities

### New Capabilities

- `roadmap-progress`: OpenSpec 进度关联、阻塞判断和可执行项排序。

### Modified Capabilities

无。

## Impact

复用 M0.2 的解析和校验，读取本项目 OpenSpec CLI 的 JSON。只观察指定工作树，不同步状态、不改动变更。
