# 医嘱老嘱未停检测器 - 使用指南

## 简介

医嘱老嘱未停检测器（Stale Order Detector）是一款用于住院HIS医嘱系统的智能检测工具。
它能够自动检测「同一患者同一药品开了新嘱但旧嘱未明确停止」的情况，帮助护士长和管床医生及时发现并处理潜在的重复执行和计费错误问题。

## 功能特性

- **智能检测**：基于规则引擎自动检测老嘱未停情况
- **多格式支持**：支持 CSV、Excel 数据导入
- **可视化报表**：生成交互式 HTML 告警报表
- **多维度统计**：支持按科室、医生、药品维度统计告警
- **命令行工具**：提供 CLI 工具便于集成和自动化

## 快速开始

### 安装

```bash
pip install -r requirements.txt
```

### 基本用法

#### 1. 分析医嘱数据

```bash
python -m src.cli analyze sample_data/orders_sample.csv --output-dir output
```

#### 2. 生成 HTML 报表

```bash
python -m src.cli report sample_data/orders_sample.csv --output report.html
```

#### 3. 导出告警数据

```bash
python -m src.cli export sample_data/orders_sample.csv --output alerts.csv --format csv
```

## 命令行参数

### analyze 子命令

```
python -m src.cli analyze <input_file> [选项]

选项:
  --output-dir, -o    输出目录（默认: output）
  --format, -f        输出格式，可选 csv/json/html（默认: csv html）
  --verbose, -v       输出详细日志
  --quiet, -q         只输出告警结果
```

### report 子命令

```
python -m src.cli report <input_file> [选项]

选项:
  --output, -o        输出文件路径（默认: report.html）
  --format, -f        报表格式（默认: html）
  --verbose, -v       输出详细日志
```

### export 子命令

```
python -m src.cli export <input_file> [选项]

选项:
  --output, -o        输出文件路径
  --type, -t          导出类型: alerts/summary（默认: alerts）
  --format, -f        导出格式: csv/json/excel（默认: csv）
  --verbose, -v       输出详细日志
```

## 数据格式

### 输入数据要求

导入的医嘱数据应包含以下字段：

| 字段名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| order_id | 字符串 | 是 | 医嘱唯一标识 |
| patient_id | 字符串 | 是 | 患者ID |
| patient_name | 字符串 | 是 | 患者姓名 |
| bed_no | 字符串 | 是 | 床号 |
| drug_code | 字符串 | 是 | 药品编码 |
| drug_name | 字符串 | 是 | 药品名称 |
| dept_id | 字符串 | 是 | 科室ID |
| doctor_id | 字符串 | 是 | 医生ID |
| start_time | 日期时间 | 是 | 医嘱开始时间 |
| end_time | 日期时间 | 否 | 医嘱结束时间（为空表示未停止） |
| status | 整数 | 否 | 医嘱状态（0=新开, 1=执行中, 2=已完成, 3=已取消） |

### 日期格式

支持以下日期格式：

- `YYYY-MM-DD HH:MM:SS`
- `YYYY-MM-DD HH:MM`
- `YYYY-MM-DD`
- `YYYY/MM/DD HH:MM:SS`
- `YYYY/MM/DD`

## 输出说明

### HTML 报表

生成的 HTML 报表包含：

- 统计卡片：总告警数、涉及患者数、涉及科室数
- 搜索框：支持按患者姓名、床号、药品名称搜索
- 告警表格：显示告警详情
- 交互功能：点击行展开详情、搜索筛选

### CSV/JSON 导出

导出的告警数据包含以下字段：

- alert_id: 告警ID
- patient_id: 患者ID
- patient_name: 患者姓名
- bed_no: 床号
- drug_name: 药品名称
- old_order_id: 旧医嘱ID
- old_order_start_time: 旧医嘱开始时间
- old_order_status: 旧医嘱状态
- new_order_id: 新医嘱ID
- new_order_start_time: 新医嘱开始时间
- doctor_id: 责任医生ID
- alert_time: 告警生成时间
- reason: 告警原因

## 配置说明

可以通过 `config.yaml` 文件自定义配置：

```yaml
time_window_days: 7       # 时间窗口（天）
alert_threshold: 1        # 告警阈值
output_format:            # 输出格式
  - csv
  - html
log_level: INFO           # 日志级别
date_format: "%Y-%m-%d %H:%M:%S"  # 日期格式
encoding: utf-8          # 文件编码
```

## 常见问题

### Q: 导入数据时出现编码错误怎么办？

A: 确保 CSV 文件编码为 UTF-8 或 GBK。工具会自动尝试多种编码格式。

### Q: 如何处理大量数据的性能问题？

A: 建议分批次处理数据，或使用 `--quiet` 参数减少日志输出。

### Q: 告警误报较多怎么调整？

A: 可以在 config.yaml 中调整 `alert_threshold` 参数，或在规则引擎中添加更多排除条件。

## 技术支持

如有问题或建议，请联系开发团队。