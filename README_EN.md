# Stale Order Detector

Automatically detects cases in the inpatient HIS order system where a new prescription for the same patient and same medication is issued but the previous prescription has not been explicitly stopped, outputting an alert list for the head nurse and attending physician to review, avoiding duplicate execution and billing errors.

## Features

- **Intelligent Detection**: Automatically identifies stale prescription scenarios using a rule engine
- **Multi-dimensional Analysis**: Supports aggregated statistics by department, doctor, and medication dimensions
- **Interactive Reports**: Generates filterable and searchable HTML alert reports
- **Flexible Import**: Supports CSV and Excel format order data
- **Mock Data**: Built-in test data generator for easy functionality verification

## Technical Architecture

- **Data Model** (`src/models.py`): Orders, patient timelines, alert records
- **Data Loader** (`src/data_loader.py`): CSV/Excel import
- **Timeline Builder** (`src/timeline_builder.py`): Group by patient + medication
- **Rule Engine** (`src/rule_engine.py`): Core detection logic
- **Alert Aggregator** (`src/alert_aggregator.py`): Multi-dimensional statistics
- **CLI Tool** (`src/cli.py`): Command-line interface
- **Report Generator** (`src/report_generator.py`): HTML visualization

## Installation

```bash
pip install -e .
```

## Dependencies

- pandas
- openpyxl
- pyyaml
- rich

## Usage

### Generate Test Data

```bash
python -m src.mock_data_generator
```

### Analyze Order Data

```bash
python -m src.cli analyze sample_data/orders_sample.csv --output-dir output/
```

### Generate HTML Report

```bash
python -m src.cli report sample_data/orders_sample.csv --output alerts.html
```

### Export Alert Data

```bash
python -m src.cli export sample_data/orders_sample.csv --output alerts.csv --type alerts
```

## Project Structure

```
stale-order-detector/
├── src/
│   ├── models.py           # Data models
│   ├── data_loader.py      # Data loading
│   ├── timeline_builder.py # Timeline construction
│   ├── rule_engine.py      # Rule engine
│   ├── alert_aggregator.py # Alert aggregation
│   ├── cli.py              # CLI entry point
│   ├── report_generator.py # HTML report generation
│   ├── mock_data_generator.py # Test data generation
│   └── ...
├── tests/                  # Unit tests
├── sample_data/            # Sample data
├── docs/                   # Documentation
└── examples/               # Examples
```

## Detection Rules

The system detects the following scenarios:
1. For the same patient and same medication, when a new order starts execution but the previous order has not been explicitly stopped (end_time is empty and status is not 2/3)
2. Overlapping old and new orders may lead to duplicate execution