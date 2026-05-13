# 医嘱老嘱未停检测器

在住院HIS医嘱系统里，自动检测「同一患者同一药品开了新嘱但旧嘱未明确停止」的情况，输出告警清单供护士长和管床医生复核，避免重复执行和计费错误。

## 功能特性

- **智能检测**：基于规则引擎自动识别老嘱未停场景
- **多维分析**：支持按科室、医生、药品维度聚合统计
- **交互式报表**：生成可筛选、可搜索的HTML告警报表
- **灵活导入**：支持CSV和Excel格式的医嘱数据
- **Mock数据**：内置测试数据生成器，便于验证功能

## 技术架构

- **数据模型** (`src/models.py`)：医嘱、患者时间线、告警记录
- **数据加载器** (`src/data_loader.py`)：CSV/Excel导入
- **时间线构建器** (`src/timeline_builder.py`)：按患者+药品分组
- **规则引擎** (`src/rule_engine.py`)：核心检测逻辑
- **告警聚合器** (`src/alert_aggregator.py`)：多维统计
- **CLI工具** (`src/cli.py`)：命令行入口
- **报表生成器** (`src/report_generator.py`)：HTML可视化

## 安装

```bash
pip install -e .
```

## 依赖

- pandas
- openpyxl
- pyyaml
- rich

## 使用方法

### 生成测试数据

```bash
python -m src.mock_data_generator
```

### 分析医嘱数据

```bash
python -m src.cli analyze sample_data/orders_sample.csv --output-dir output/
```

### 生成HTML报表

```bash
python -m src.cli report sample_data/orders_sample.csv --output alerts.html
```

### 导出告警数据

```bash
python -m src.cli export sample_data/orders_sample.csv --output alerts.csv --type alerts
```

## 项目结构

```
stale-order-detector/
├── src/
│   ├── models.py           # 数据模型
│   ├── data_loader.py      # 数据加载
│   ├── timeline_builder.py # 时间线构建
│   ├── rule_engine.py      # 规则引擎
│   ├── alert_aggregator.py # 告警聚合
│   ├── cli.py              # CLI入口
│   ├── report_generator.py # HTML报表
│   ├── mock_data_generator.py # 测试数据生成
│   └── ...
├── tests/                  # 单元测试
├── sample_data/            # 示例数据
├── docs/                   # 文档
└── examples/               # 示例
```

## 检测规则说明

系统检测以下场景：
1. 同一患者同一药品，新嘱开始执行但旧嘱尚未明确停止（end_time为空且status非2/3）
2. 新老嘱时间重叠可能导致重复执行

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |