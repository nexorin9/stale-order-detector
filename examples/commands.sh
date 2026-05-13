# 示例命令

## 示例 1: 基本分析

```bash
# 分析医嘱数据
python -m src.cli analyze sample_data/orders_sample.csv --output-dir output
```

## 示例 2: 生成 HTML 报表

```bash
# 生成可视化报表
python -m src.cli report sample_data/orders_sample.csv --output report.html
```

## 示例 3: 导出告警为 JSON

```bash
# 导出告警数据
python -m src.cli export sample_data/orders_sample.csv --output alerts.json --format json
```

## 示例 4: 详细日志模式

```bash
# 查看详细执行信息
python -m src.cli analyze sample_data/orders_sample.csv --verbose
```

## 示例 5: 安静模式（只输出告警）

```bash
# 只输出告警结果
python -m src.cli analyze sample_data/orders_sample.csv --quiet
```

## 示例 6: 从已保存的告警生成报表

```bash
# 使用之前导出的 JSON 告警文件生成报表
python -m src.cli report output/alerts.json --output report.html
```

## 示例 7: 生成 Mock 数据并分析

```bash
# 在 Python 中生成测试数据
python -c "
from src.mock_data_generator import generate_mock_orders, save_to_csv
orders = generate_mock_orders(patient_count=5, orders_per_patient=3, include_stale=True)
save_to_csv(orders, 'sample_data/mock_orders.csv')
print(f'Generated {len(orders)} orders')
"

# 分析生成的 Mock 数据
python -m src.cli analyze sample_data/mock_orders.csv --output-dir output
```