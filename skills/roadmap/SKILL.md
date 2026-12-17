---
name: roadmap
description: 用项目的 openspec/roadmap.md 和只读 CLI 规划多轮 Initiative、核对 Change 依赖、查询进度、推荐下一项或记录阶段收尾。适用于跨 Change 工作；单个变更的提案、实施和归档仍用原生 OpenSpec。
---

# Roadmap

先确定用户要查的**业务项目工作树**。从该项目读取 `AGENTS.md`、`openspec/roadmap.md` 和相关决策。只查进度时不改文件、不启动或归档 Change。

## 定位工具

将 `TOOL` 设为本 `SKILL.md` **解析软链接后的文件所在目录向上两级**，即包含 `roadmap` 的仓库根目录；若只有复制件，使用用户指定的工具仓库路径。`PROJECT` 是业务项目根目录的绝对路径。二者可以不同，始终传 `--root`。

```sh
"$TOOL/roadmap" validate --root "$PROJECT" --json
"$TOOL/roadmap" status --root "$PROJECT" --json
"$TOOL/roadmap" next --root "$PROJECT" --json
```

按意图选一条即可。先看退出码与 `issues`。1 表示计划错误，说明文件行和相关编号；2 表示读取或执行失败，核对路径、Python 和 `openspec list --all --json`。缺少工具时说明如何指向完整仓库；缺少计划时提供 `$TOOL/examples/roadmap.md` 作为格式参考。仅静态校验成功不能证明进度，信息缺失时不要猜测或自行初始化。

## 推荐与交接

先给出本轮目标、推荐编号和理由。按 `next` 返回的顺序区分继续在途项和规划候选；列出关键的 `blocked_by` 及对应状态。无推荐时区分已完成、仍受阻和需要核对。结论仅覆盖所查工作树；需要确认交付时核对目标分支和验收证据。

## 按授权更新计划

只修改已获授权的规划内容，遵循 `$TOOL/docs/design.md` 的格式。保留历史编号与有效决策，依赖仅写 Change 编号。调整时指出影响的下游；若目标被替代，用 `Closed` 记录原因和遗留去向，另建新编号。不要把阶段关闭当作原生归档。

仅据已有验收记录填写 `Outcome` 并引用依据。任务全勾选或目录移入归档都不足以推断 `passed`。若结论缺失或冲突，报告具体缺口。修改后运行 `validate` 并列出变动编号、受影响的工作和剩余警告。业务范围不变时复用已有决定，不另设审批步骤。
