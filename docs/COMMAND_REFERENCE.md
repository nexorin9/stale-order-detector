# 命令参考

## CLI 命令总览

医嘱老嘱未停检测器提供三个主要子命令：

- `analyze` - 分析医嘱数据
- `report` - 生成报表
- `export` - 导出数据

## analyze

分析医嘱数据文件，检测老嘱未停情况。

```bash
python -m src.cli analyze <input_file> [选项]
```

### 参数

| 参数 | 说明 |
|------|------|
| input_file | 医嘱数据文件路径（CSV 或 Excel） |

### 选项

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `-o, --output-dir DIR` | 输出目录 | output |
| `-f, --format FORMAT` | 输出格式（可多个） | csv html |
| `-v, --verbose` | 输出详细日志 | False |
| `-q, --quiet` | 只输出告警结果 | False |

### 示例

```bash
# 基本分析
python -m src.cli analyze data/orders.csv

# 指定输出目录
python -m src.cli analyze data/orders.csv -o results

# 输出 JSON 格式
python -m src.cli analyze data/orders.csv -f json

# 详细日志模式
python -m src.cli analyze data/orders.csv -v
```

## report

生成 HTML 可视化报表。

```bash
python -m src.cli report <input_file> [选项]
```

### 参数

| 参数 | 说明 |
|------|------|
| input_file | 医嘱数据文件或告警 JSON 文件路径 |

### 选项

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `-o, --output FILE` | 输出文件路径 | report.html |
| `-f, --format FORMAT` | 报表格式 | html |
| `-v, --verbose` | 输出详细日志 | False |

### 示例

```bash
# 基本报表生成
python -m src.cli report data/orders.csv

# 指定输出路径
python -m src.cli report data/orders.csv -o my_report.html

# 从已有的告警 JSON 生成报表
python -m src.cli report output/alerts.json -o report.html
```

## export

导出告警数据。

```bash
python -m src.cli export <input_file> [选项]
```

### 参数

| 参数 | 说明 |
|------|------|
| input_file | 医嘱数据文件或告警 JSON 文件路径 |

### 选项

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `-o, --output FILE` | 输出文件路径 | alerts.{format} |
| `-t, --type TYPE` | 导出类型：alerts/summary | alerts |
| `-f, --format FORMAT` | 导出格式：csv/json/excel | csv |
| `-v, --verbose` | 输出详细日志 | False |

### 示例

```bash
# 导出为 CSV
python -m src.cli export data/orders.csv -o alerts.csv

# 导出为 JSON
python -m src.cli export data/orders.csv -f json -o alerts.json

# 导出统计摘要
python -m src.cli export output/alerts.json -t summary -o summary.csv
```

## 退出码

| 退出码 | 说明 |
|--------|------|
| 0 | 成功 |
| 1 | 失败（错误） |

## 环境变量

暂无。

## 配置文件

可通过 `config.yaml` 文件配置默认行为。详见 USER_GUIDE.md。