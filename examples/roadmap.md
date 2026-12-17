# 导出工具路线图（示例）

## M1: 交付 CSV 导出
- Priority: P0

用户可以下载当前筛选结果。沿用已有权限，验收时核对行数和中文内容。

### M1.1: export-filtered-csv
- Depends on: M0.1

### M1.2: download-csv
- Depends on: M1.1

## M2: 补充导出帮助
- Priority: P2

### M2.1: explain-download
- Depends on: M1.2

## 归档

## M0: 确认格式兼容性
- Priority: P0
- Closed: 2026-12-17 已完成对照，改为只交付 CSV，后续见 M1。

### M0.1: compare-export-formats
- Outcome: passed

对照结果：测试软件能直接打开 CSV，无法打开 JSON。验收的是对照实验，而非 JSON 支持。
