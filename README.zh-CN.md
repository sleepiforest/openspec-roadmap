# OpenSpec Roadmap

[English](README.md) · **简体中文**

在多个 [OpenSpec](https://github.com/Fission-AI/OpenSpec) Change 之间选择下一项可做的工作。这个独立的只读 CLI 把项目的 `openspec/roadmap.md` 与实际任务和归档记录对照，检查依赖，解释阻塞原因。它不会创建、修改或归档 Change。

## 快速试用

需要 Python 3.10+，仅使用标准库。`status` 和 `next` 需要 `PATH` 中的 OpenSpec CLI（已用 2.3.0 验证）。保留 `roadmap` 和 `plan.py` 在同一目录。从本仓库根目录运行：

```sh
./roadmap validate
./roadmap status
./roadmap next
```

| 命令 | 用途 |
| --- | --- |
| `validate` | 检查格式、重复声明、未知引用和环路。OpenSpec 不可用时仍做静态校验并警告。 |
| `status` | 查看全部条目的状态和未满足的直接前置。 |
| `next` | 按顺序列出可继续或可开始的工作；没有可推荐项时说明原因。 |

终端诊断使用中文。传入 `--json` 可获取便于程序读取的状态和编号。

## 在其他项目中使用

在已有 OpenSpec 的项目中创建 UTF-8 文件 `openspec/roadmap.md`。例如：

```markdown
# Roadmap

## M0: 交付首版导出
- Priority: P0

目标：用户可下载当前筛选结果。共同决策：仅 CSV。验收：下载行数与筛选结果一致。

### M0.1: export-filtered-csv

### M0.2: download-csv
- Depends on: M0.1
```

没有匹配记录时，M0.1 是可规划的候选，M0.2 等待它通过验收并归档。先写候选名称，准备实施时再用 OpenSpec 创建对应的 Change。

从工具仓库运行，`--root` 指向目标工作树根目录，不是 `openspec/` 子目录。省略它则使用当前目录。

```sh
PROJECT=/path/to/your/project
./roadmap validate --root "$PROJECT"
./roadmap status --root "$PROJECT" --json
./roadmap next --root "$PROJECT"
```

### 格式与解锁

- 每轮 Initiative 使用 `## M0: 标题`，下方必填 `- Priority: P0`。P0 最优先，P3 最低。同级先推荐在途项，再按文档顺序。
- 每项使用 `### M0.1: change-name`。编号稳定且唯一，阶段从 0、项从 1 起，不补零。名称与 OpenSpec 对应，不含归档日期前缀。
- 可选 `- Depends on: M0.1, M1.2`，可跨阶段，全部前置均须通过。只引用 Change 编号。标题和字段顶格写，使用英文冒号。
- 按验收证据写入 `- Outcome: passed`、`failed`、`stopped` 或 `superseded`。只有**唯一匹配、任务数非零且全部完成、已归档并标明 `passed`** 的项才会解锁下游。
- 阶段结束时，在首项之前写 `- Closed: 原因和去向`。关闭只停止排期，不代替 Change 验收或归档。

参见[本项目计划](openspec/roadmap.md)、[跨阶段样例](examples/roadmap.md)、[设计说明](docs/design.md)和[上游讨论](docs/references.md)。单独复制样例不会复制归档记录。

## 自动化

加 `--json` 后，标准输出为一个 JSON 对象，日志写到标准错误。`issues` 列出诊断；查询结果的 `items` 包含 `state`、`created` 和 `blocked_by`，`next` 是有序编号数组。只查所选工作树，不判断是否已合入主干。

`READY` 和 `IN_PROGRESS` 可推荐。`BLOCKED` 表示依赖未满足，`REVIEW` 需核对归档和结论，`UNKNOWN` 表示证据缺失或重名冲突。只有 `DONE` 满足前置。`next` 为空不代表全部完成。

退出码：`0` 成功（可带警告），`1` 计划无效，`2` 用法、文件或查询环境错误。

## Agent 接入

在 [OpenCode 配置](https://opencode.ai/docs/skills/#sources)的 `skills` 数组中加入本仓库的 `skills` 目录，保留已有条目，例如：

```json
{
  "skills": ["/path/to/openspec-roadmap/skills"]
}
```

在目标项目中请求 `@roadmap 下一步做什么？`。也可直接引用 [SKILL.md](skills/roadmap/SKILL.md)。只复制 Skill 文件不会带上 CLI。

## 开发检查

从仓库根目录运行。单元和 CLI 测试用隔离数据；最后一条命令检查 OpenSpec 规格与变更，不检查 Roadmap 依赖。

```sh
python3 -m unittest discover -s tests
openspec validate --all --strict
```
