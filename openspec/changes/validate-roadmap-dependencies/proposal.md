# Proposal

## Why

一条写错的依赖可能让 Agent 提前启动下游工作。需要一个可在终端和自动化中重复执行的只读检查入口。

## What Changes

- 增加 `roadmap validate`，支持项目根目录选择、人读诊断和 JSON。
- 检查结构、唯一性、跨阶段引用及循环，并指出已终止的前置项。
- 区分静态错误、需关注的风险和外部工具故障。

## Capabilities

### New Capabilities

- `roadmap-validation`: 读取计划、校验依赖图并报告可定位的诊断。

### Modified Capabilities

无。

## Impact

新增标准库 Python 命令和测试，复用现有 `tests/test_plan.py` 的失败用例。静态校验不依赖网络或可用的 OpenSpec CLI。
