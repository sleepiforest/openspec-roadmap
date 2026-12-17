# Proposal

## Why

新会话需要知道从哪里读取计划、怎样解释命令结果，以及目标变化时哪些决定需要更新。把这些约定留在可复用的 Skill 中，避免项目各自复制操作清单。

## What Changes

- 提供项目可引用的 `roadmap` Skill，覆盖规划、查询、调整和阶段收尾。
- 复用命令返回的依赖结论；只在有授权时更新计划，研发仍走原生 OpenSpec。
- 用本项目和隔离示例演练，说明接入方式及失败处理。

## Capabilities

### New Capabilities

- `roadmap-assistance`: Agent 基于已有计划和 CLI 证据为用户管理阶段。

### Modified Capabilities

无。

## Impact

新增仓库内 `skills/roadmap/SKILL.md` 和接入说明。无需修改全局配置、上游 Skill 或其他项目。
