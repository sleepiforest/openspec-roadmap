# Tasks

## 1. 解析与依赖图

- [x] 1.1 复用暂停前的 `tests/test_plan.py`，先确认失败原因，再实现 Markdown 解析；运行 `python3 -m unittest discover -s tests -p 'test_plan.py'` 验证标题、围栏、字段和错误位置。
- [x] 1.2 补充跨阶段回路、错误分隔符、重复名称和前置终止的回归用例，验证合法的向前引用通过、环路可定位、失败前置给出警告。

## 2. 终端入口

- [x] 2.1 实现 `roadmap validate`、`--root` 和 `--json`，用有效、错误和缺失的计划分别验证退出码 0、1、2，断言查询前后文件一致。
- [x] 2.2 加入活动项关联检查，验证未登记项只警告、外部工具缺失时仍能查出静态错误；按 README 示例从根目录运行 `./roadmap validate`。
