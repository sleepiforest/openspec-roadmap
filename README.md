# OpenSpec Roadmap

**English** · [简体中文](README.zh-CN.md)

OpenSpec Roadmap helps you and your AI agent break a product goal into releases or milestones and decide what each one should deliver.

## Why a Roadmap?

OpenSpec Roadmap depends on [OpenSpec](https://github.com/Fission-AI/OpenSpec). OpenSpec's default workflow organizes requirements, design and tasks around one Change. It can show how the payment feature is progressing, but does not include a product roadmap for deciding which features belong in the first release and which can wait.

Suppose your goal is to **help merchants run an online store**. If merchants can handle shipping and refunds manually at first, you can launch as soon as customers can complete a purchase:

| Release / milestone | What can users do? |
| --- | --- |
| V1 / M0 | Online transactions: customers can browse products, place orders and pay. |
| V2 / M1 | Order fulfillment: merchants can ship orders and customers can track delivery. |
| V3 / M2 | After-sales support: customers can request refunds and check their status. |

## Where do goals and tasks belong?

Roadmap groups related Changes into milestones called **Initiatives**. In this example, each release is an Initiative. All three share one `openspec/roadmap.md` file, with no separate release directories.

```text
project/
  openspec/
    roadmap.md                  # new: product goal, version requirements and dependencies
    roadmaps/archive/           # optional: manually archived closed milestones
    changes/
      pay-order/tasks.md        # native OpenSpec: implementation tasks for payment
```

For example, V1's payment requirement is `M0.3: pay-order` in the plan and depends on ordering, `M0.2`. When ready to implement payment, use OpenSpec to create the matching `pay-order` Change and put tasks such as displaying the amount due and updating order status in its `tasks.md`.

## Install with your Agent

Send this request to your coding agent once to use the Skill across projects:

> Read https://github.com/sleepiforest/openspec-roadmap/blob/main/docs/agent-guide.md and follow it to install OpenSpec Roadmap globally for my current Agent.

**For AI:** Read the [operation guide](docs/agent-guide.md) before installing, updating or migrating. Follow the [Skill instructions](skills/openspec-roadmap/SKILL.md) for planning and queries, and consult the [format reference](skills/openspec-roadmap/references/format.md) when writing or changing a plan.

## Use

> `@openspec-roadmap I want to help merchants run an online store. How many releases would you suggest, and what should each deliver?`

> `@openspec-roadmap Help me break down V1's requirements and their dependencies.`

> `@openspec-roadmap Can we start implementing payments now? What's still blocking us?`

> `@openspec-roadmap If we move delivery tracking into V1, which other requirements need to change?`
