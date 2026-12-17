# OpenSpec Roadmap

## M0: 用本项目验证最小可用的 Roadmap

- Priority: P0

目标：让一个新会话只读项目计划和 OpenSpec 记录，就能说清下一项可做的工作及阻塞原因。

共同决策：每轮 Initiative 可以独立关闭、归档。方案 C 只声明 Change 编号依赖，跨阶段也适用。不引入成果表达式、任务进度副本、数据库或 OpenSpec 补丁。首版使用一份 Markdown、Python 3.10+ 标准库和一个可复用的 Skill。

完成条件：在本仓库和隔离样例中验证合法计划、错误诊断、前置失败、正常解锁和阶段收尾；人读与 JSON 的推荐一致；只读查询不修改项目文件。

### M0.1: define-roadmap-format

明确人和工具共同使用的格式、稳定编号、关闭和归档规则，提供可复制的最小示例。

### M0.2: validate-roadmap-dependencies

- Depends on: M0.1

实现 `roadmap validate`，定位编号冲突、非法引用和循环，提示需要改道的依赖。

### M0.3: query-roadmap-progress

- Depends on: M0.2

实现 `roadmap status` 和 `roadmap next`，区分执行进度、验收结论与推荐次序。

### M0.4: add-roadmap-skill

- Depends on: M0.2, M0.3

让 Agent 根据共同决策维护计划、查询进度和收尾。用本项目演练一次，不增加审批层。
