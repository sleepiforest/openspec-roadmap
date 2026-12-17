# Tasks

## 1. 独立分发目录与 CLI

- [x] 1.1 在 `tests/` 添加隔离回归：只复制 Skill 目录，从另一目录按路径执行随附 CLI，显式指定业务根目录。先确认旧布局因缺少随附脚本失败；用隔离的 OpenSpec 记录核对推荐、阻塞和只读行为。
- [x] 1.2 将 `roadmap` 与 `plan.py` 一起放入 `skills/openspec-roadmap/scripts/`，保持可执行入口和单一实现，更新解析器测试的导入。用 `python3 -m unittest discover -s tests` 确认随附脚本和根目录 `./roadmap` 的参数、输出与退出码一致。
- [x] 1.3 将 CLI 帮助、自有诊断、结果及代码注释改为英文。更新原中文断言，覆盖有效输入、无效依赖和缺少 OpenSpec 时的英文反馈，核对退出码 0/1/2、JSON 字段、来源行号和日志分流。

## 2. Skill 与首次使用

- [x] 2.1 将 Skill 名称、目录和入口统一为 `openspec-roadmap`，用英文重写 `SKILL.md`，同步仓库使用指引的路径。确认所有执行示例都从 Skill 内定位脚本并传入业务项目的 `--root`，无需配置 `roadmap` 的 `PATH`。
- [x] 2.2 随包提供英文 `references/format.md` 和 `assets/roadmap.md`，整理旧文档与样例链接。仅使用分发目录中的资源检查示例：无同名记录时第一项可推荐、第二项受阻；说明归档与验收的解锁条件。
- [x] 2.3 对照规格逐项核对 Skill 指令和示例：显式调用、无计划时只读询问、获准后规划和校验、授权调整、人工归档、单个 Change 使用原生流程，以及用户语言和项目语言不一致的情况。
- [x] 2.4 保留本机 OpenCode 直接引用源码仓库 `skills/` 父目录的方式。核对新版目录树中本工具仅有 `skills/openspec-roadmap/SKILL.md` 一个入口，仓库使用指引说明在所引用的主工作树更新后由 `@roadmap` 切换至 `@openspec-roadmap`。沿用原配置，不另装副本，不改业务计划及历史归档。

## 3. 公开使用说明与许可

- [x] 3.1 核对英文和简体中文首页的定位及指向共用英文 Agent 操作指南的安装请求，并核对指南中的 `sleepiforest/openspec-roadmap`、当前 Agent 标识、用户级参数、显式追加目标、共享目录说明、无 Node.js 时的整目录安装，以及不写业务项目的约束。
- [x] 3.2 核对双语首页和指南中的显式调用，以及指南中的新旧名称迁移、两种来源的更新与卸载和独立 CLI 示例。分别对照指南的网店示例与随附 CSV 样例核对预期输出、语言变化和依赖缺失说明，确保未承诺未经验证的平台支持。
- [x] 3.3 添加 MIT `LICENSE`，核对 `Copyright (c) 2026 Jacky Lian`、维护者联系方式、第三方引用和公开链接。检查拟公开文件及提交元数据，清理确认不宜公开的内容，报告需要维护者处理的历史问题。

## 4. 持续集成与交付检查

- [x] 4.1 配置 GitHub Actions 在推送与拉取请求时以单一环境运行 Python 测试。核对工作流触发条件，在仓库根目录执行同一命令 `python3 -m unittest discover -s tests`，确认包含分发回归，不增加 Agent 或操作系统兼容性测试。
- [x] 4.2 在本工作树运行 `./roadmap validate`、`openspec validate --all --strict` 和 `./roadmap next --json`，对照实际清单解释警告及推荐结果。记录本地检查结果与尚未运行的远端 CI，不将任务勾选视为验收、归档或发布。

## Verification

- 2026-12-17：从 Git 暂存区导出干净副本，两个入口均可执行，Python 3.10 下 `python3 -m unittest discover -s tests` 通过 35 项。远端 GitHub Actions 尚未运行。
- `openspec validate --all --strict` 通过 5 项。`./roadmap validate` 退出 0，提示本变更未列入项目的 `openspec/roadmap.md`。`./roadmap next --json` 的推荐为空：对照 `openspec list --all --json`，M0 的四项任务均已勾完，但对应 Change 尚未归档，状态均为 `REVIEW`。
- 使用真实 OpenSpec 和隔离的 CSV 样例走查：两个入口均推荐 M0.1；仅有已完成的归档时 M0.2 仍受阻，补齐 `Outcome: passed` 后推荐 M0.2。查询前后业务文件一致。未进行跨客户端或操作系统兼容性验证。
