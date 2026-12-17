# Spec Delta

## Purpose

让使用不同 Coding Agent 的用户通过同一份仓库说明完成用户级安装，并在多个业务项目中显式调用 OpenSpec Roadmap。用户只需维护各项目自己的计划，工具和说明随 Skill 一起分发。

## ADDED Requirements

### Requirement: 面向当前 Agent 的用户级安装

安装说明 SHALL 默认只以当前 Agent 为安装目标，作用域为当前用户的所有项目。仅在用户明确指定时才为其他 Agent 安装。安装不得要求在业务项目中初始化 OpenSpec、创建计划或写入项目级配置。

#### Scenario: 用户只提供仓库地址
- **WHEN** 用户让当前 Agent 阅读 README 并安装，未指定其他 Agent
- **THEN** Agent 通过 README 进入共用英文操作指南，选择当前 Agent 的用户级目标，不批量安装，不改业务工作树，并提示共享技能目录可能被其他客户端发现

#### Scenario: 用户明确指定其他 Agent
- **WHEN** 用户要求同时为另一款 Agent 安装
- **THEN** 说明支持选择指定的额外目标，使用同一份 Skill 内容，不要求为每个项目重复安装

### Requirement: 独立可用的 Skill 目录

`openspec-roadmap` SHALL 按 Agent Skills 格式分发，完整目录包含运行 CLI、理解计划格式和参考示例所需的项目文件。安装后无需保留工具源码仓库、安装 Node.js 运行时依赖或把 `roadmap` 加入 `PATH`。

#### Scenario: 缺少 Node.js
- **WHEN** 用户无法使用首选安装工具
- **THEN** 首页链接的操作指南提供把完整 Skill 目录安装到当前 Agent 用户级目录的手动步骤，并指出只复制 `SKILL.md` 不足以运行

#### Scenario: 从另一工作树发起查询
- **WHEN** 仅有完整 Skill 目录、Python 3.10+ 和可用的 OpenSpec CLI，用户在已有计划的项目中请求下一项工作
- **THEN** Agent 可通过随附脚本查询指定业务工作树并解释推荐和阻塞原因，无需切换到工具仓库；用户也可直接按路径调用该 CLI

#### Scenario: OpenSpec CLI 不可用
- **WHEN** 计划可读，但无法获取 OpenSpec 的实际变更记录
- **THEN** 静态校验仍可报告计划问题并提示限制；查询进度或下一步时说明缺失的依赖，不凭静态校验推测推荐

### Requirement: 按用户意图启用

Skill SHALL 以 `openspec-roadmap` 为名称，优先支持客户端原生显式调用，也接受明确的 Roadmap 管理请求。普通需求讨论及单一 Change 的提案、实施和归档不自动引入 Roadmap 流程。

#### Scenario: 首次查询没有计划
- **WHEN** 用户显式请求查看进度，项目中没有 `openspec/roadmap.md`
- **THEN** Agent 说明缺少计划并询问是否需要规划，不创建文件、不启动 Change

#### Scenario: 用户请求创建计划
- **WHEN** 用户要求为已有 OpenSpec 项目创建 Roadmap
- **THEN** Agent 根据已有规格、Changes 和项目决策讨论目标及依赖，按确认的范围创建计划并校验，不自动创建或归档 Change

#### Scenario: 仅要求实施一个 Change
- **WHEN** 用户要求实施指定的 OpenSpec Change，未提出 Roadmap 管理请求
- **THEN** 继续使用原生 OpenSpec 流程，不强制用户建立或更新 Roadmap

### Requirement: 可独立维护的安装说明

英文和简体中文首页及其共用的英文 Agent 操作指南 SHALL 提供一致的使用说明：首页提供指向指南的安装入口，指南承载安装、更新、卸载和旧名称迁移细节，并包含可复制的计划和预期结果。说明须区分工具文件和用户的业务数据。

#### Scenario: 维护或移除安装
- **WHEN** 用户更新或卸载通过通用安装工具或手动方式安装的 Skill
- **THEN** 可按原安装方式定位并处理本工具，不删除业务计划、归档、无关 Skill 或其他配置

#### Scenario: 从原有安装迁移
- **WHEN** 用户原来通过工具仓库加载名为 `roadmap` 的 Skill
- **THEN** 文档说明如何切换至 `openspec-roadmap`，区分 Skill 名称与保留的 CLI 名称 `roadmap`，无需迁移业务计划

### Requirement: 保留源码目录加载方式

对于已将源码仓库 `skills/` 父目录设为用户级搜索来源的 Agent，仓库 SHALL 在该来源下提供唯一的 `openspec-roadmap` 入口。迁移无需修改父目录配置、另行安装副本或搬移业务数据。

#### Scenario: 已引用的源码工作树更新至新版
- **WHEN** 用户原来从该父目录加载 `roadmap`，所引用的工作树更新至新版并重新加载 Skill
- **THEN** 用户可从原搜索来源显式调用 `openspec-roadmap`，该来源不再提供旧的 `roadmap` Skill 别名；根目录 `./roadmap` 仍可用，原有计划及历史归档无需修改

### Requirement: 英文工具界面与项目语言

Skill、格式参考、分发示例及 CLI 自有的帮助、结果和诊断 SHALL 使用英文。Agent 按用户语言交流，按目标项目约定撰写计划。CLI 保留原命令、退出码、JSON 结构、状态值和推荐语义。

#### Scenario: 中文用户维护英文项目
- **WHEN** 用户用中文要求调整采用英文约定的项目计划
- **THEN** Agent 用中文解释调整，以英文撰写新增的计划正文，保留既有编号和有效决策，校验后说明下游影响

#### Scenario: 自动化读取错误
- **WHEN** 使用 `validate --json` 检查含未知依赖的计划
- **THEN** 退出码为 1，标准输出仅含一个 JSON 对象，`issues` 提供英文诊断、原始编号、文件和行号，日志仍写入标准错误
