# OpenSpec Roadmap

[English](README.md) · **简体中文**

OpenSpec Roadmap 帮你和 AI 把一个产品目标拆成多个版本或里程碑，明确每个阶段交付什么、包含哪些需求。

## 为什么需要 Roadmap？

OpenSpec Roadmap 依赖 [OpenSpec](https://github.com/Fission-AI/OpenSpec)。OpenSpec 的默认工作流围绕单个变更（Change）组织需求、方案和任务。它能告诉你「支付功能做到了哪一步」，但没有内置的产品路线图来回答「第一版要交付哪些功能，哪些可以等到下一版」。

比如，目标是**让商家能够在线经营店铺**。如果商家初期可以手动发货和退款，就可以先让顾客完成购买，再分版本完善履约和售后：

| 版本 / 里程碑 | 交付结果 |
| --- | --- |
| V1 / M0 | 完成线上交易：顾客能够浏览商品、下单并支付。 |
| V2 / M1 | 支持订单履约：商家能够发货，顾客能够追踪物流。 |
| V3 / M2 | 改善售后体验：顾客能够申请退款并查询进度。 |

## 从产品目标到任务，分别写在哪里？

Roadmap 新增了**里程碑（Initiative）**，用来组织一组相关的 Change。例子中的三个版本就是三个里程碑，共用一份 `openspec/roadmap.md`，不需要为每个版本建目录。

```text
项目/
  openspec/
    roadmap.md                  # 新增：产品目标、各版本的需求和依赖
    roadmaps/archive/           # 可选：手工归档的已关闭里程碑
    changes/
      pay-order/tasks.md        # 原生 OpenSpec：支付 Change 的实施任务
```

例如，V1 的「支付」在计划里记为 `M0.3: pay-order`，依赖「下单」`M0.2`。准备做支付时，再用 OpenSpec 创建同名的 `pay-order` 变更，把「展示应付金额」「更新订单状态」等任务写进它的 `tasks.md`。

## 让 Agent 安装

把下面这句话发给你的 Coding Agent，安装一次即可在所有项目中使用：

> 请阅读 https://github.com/sleepiforest/openspec-roadmap/blob/main/docs/agent-guide.md 并按指南为当前 Agent 全局安装 OpenSpec Roadmap。

**给 AI 的文档**：安装、更新或迁移前，先读[操作指南](docs/agent-guide.md)；规划和查询时，按 [Skill 指令](skills/openspec-roadmap/SKILL.md)操作，编写或修改计划时再查[格式说明](skills/openspec-roadmap/references/format.md)。

## 使用

> `@openspec-roadmap 我想让商家能在线开店。你建议分几个版本上线？每版交付什么？`

> `@openspec-roadmap 帮我拆分 V1 的需求，并梳理它们的依赖。`

> `@openspec-roadmap 现在可以开始做支付了吗？还缺什么前置条件？`

> `@openspec-roadmap 如果把物流追踪提前到 V1，哪些需求也要跟着调整？`
