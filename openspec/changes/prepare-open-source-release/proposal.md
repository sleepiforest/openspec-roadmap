# Proposal

## Why

用户希望从仓库首页了解 OpenSpec Roadmap，再把操作指南交给正在使用的 Coding Agent，让它完成安装，之后在不同项目里按需调用。现有 Skill 需要从工具仓库根目录寻找 CLI、格式说明和示例，单独安装 Skill 目录会丢失这些文件。

## What Changes

- **BREAKING**：将全局 Skill 从 `roadmap` 更名为 `openspec-roadmap`，同步更新显式调用示例和旧安装迁移说明。CLI 仍叫 `roadmap`。
- 将脚本、格式说明和示例随 Skill 一起分发。首页提供指向操作指南的可复制安装请求；指南默认仅为当前 Agent 做用户级安装，优先用 `npx skills add`，无 Node.js 时可手动安装完整目录。无需将 `roadmap` 加入 `PATH`。
- 区分安装、首次规划和只读查询。用户显式调用或明确提出 Roadmap 管理请求时才介入；安装不创建业务文件，单个 Change 继续使用原生 OpenSpec。
- **BREAKING**：CLI 的人读输出和诊断改为英文。保留命令、退出码、JSON 结构和状态值；解析旧中文提示的调用方应改用结构化结果。
- 提供英文优先的双语 README、共用的英文 Agent 操作指南、英文 Skill、格式说明和可复制示例。Agent 跟随用户语言交流，生成的计划沿用目标项目语言。
- 为 `sleepiforest/openspec-roadmap` 准备 MIT 许可证、发布内容检查和 GitHub Actions 自动化测试。

## Capabilities

### New Capabilities

- `roadmap-distribution`: 定义全局 Skill 的独立分发、安装与维护范围、显式入口和首次使用体验，以及公开使用说明和 CLI 语言约定。

### Modified Capabilities

无。既有的依赖判定、推荐次序、验收和手工归档规则沿用原约定。

## Impact

涉及 `skills/`、`roadmap`、`plan.py`、测试、双语 README、示例、文档、仓库内的入口引用、`LICENSE` 和 GitHub Actions。运行时仍使用 Python 3.10+ 标准库；查询真实进度仍需 OpenSpec CLI。

本次准备公开分发所需的仓库内容，不新增业务功能、自研安装器、平台插件或 MCP 服务，不安排 Agent 或操作系统兼容性测试和验证。创建远端仓库、推送和发布版本由维护者另行决定。
