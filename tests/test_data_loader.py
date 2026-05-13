"""数据加载器单元测试。"""
import csv
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from src.data_loader import (
    CSVLoader,
    ExcelLoader,
    DataValidator,
    parse_date,
    load_orders,
)
from src.exceptions import DataLoadError, ValidationError


class TestParseDate:
    """日期解析测试。"""

    def test_parse_date_standard_format(self):
        """测试标准格式。"""
        assert parse_date("2024-01-15 10:30:00") == datetime(2024, 1, 15, 10, 30, 0)
        assert parse_date("2024-01-15") == datetime(2024, 1, 15, 0, 0, 0)

    def test_parse_date_slash_format(self):
        """测试斜杠格式。"""
        assert parse_date("2024/01/15 10:30:00") == datetime(2024, 1, 15, 10, 30, 0)
        assert parse_date("2024/01/15") == datetime(2024, 1, 15, 0, 0, 0)

    def test_parse_date_invalid(self):
        """测试无效日期。"""
        assert parse_date("invalid") is None
        assert parse_date("") is None
        assert parse_date(None) is None

    def test_parse_date_with_time(self):
        """测试带时间的格式。"""
        assert parse_date("2024-01-15 10:30") == datetime(2024, 1, 15, 10, 30, 0)


class TestDataValidator:
    """数据验证器测试。"""

    def test_validate_required_fields_pass(self):
        """测试必填字段验证通过。"""
        data = [
            {
                "order_id": "O001",
                "patient_id": "P001",
                "patient_name": "张三",
                "bed_no": "001",
                "drug_code": "D001",
                "drug_name": "阿司匹林",
                "dept_id": "D01",
                "doctor_id": "DOC001",
                "start_time": "2024-01-15 10:00:00",
            }
        ]
        validator = DataValidator()
        errors = validator.validate_required_fields(data)
        assert len(errors) == 0

    def test_validate_required_fields_missing(self):
        """测试必填字段缺失。"""
        data = [{"order_id": "O001"}]
        validator = DataValidator()
        errors = validator.validate_required_fields(data)
        assert len(errors) > 0

    def test_validate_status_valid(self):
        """测试状态验证通过。"""
        data = [
            {
                "order_id": "O001",
                "patient_id": "P001",
                "patient_name": "张三",
                "bed_no": "001",
                "drug_code": "D001",
                "drug_name": "阿司匹林",
                "dept_id": "D01",
                "doctor_id": "DOC001",
                "start_time": "2024-01-15 10:00:00",
                "status": "1",
            }
        ]
        validator = DataValidator()
        errors = validator.validate_status(data)
        assert len(errors) == 0

    def test_validate_status_invalid(self):
        """测试状态值无效。"""
        data = [
            {
                "order_id": "O001",
                "patient_id": "P001",
                "patient_name": "张三",
                "bed_no": "001",
                "drug_code": "D001",
                "drug_name": "阿司匹林",
                "dept_id": "D01",
                "doctor_id": "DOC001",
                "start_time": "2024-01-15 10:00:00",
                "status": "5",
            }
        ]
        validator = DataValidator()
        errors = validator.validate_status(data)
        assert len(errors) > 0


class TestCSVLoader:
    """CSV加载器测试。"""

    def test_load_csv_utf8(self):
        """测试 UTF-8 编码加载。"""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, encoding="utf-8"
        ) as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "order_id",
                    "patient_id",
                    "patient_name",
                    "bed_no",
                    "drug_code",
                    "drug_name",
                    "dept_id",
                    "doctor_id",
                    "start_time",
                ],
            )
            writer.writeheader()
            writer.writerow(
                {
                    "order_id": "O001",
                    "patient_id": "P001",
                    "patient_name": "张三",
                    "bed_no": "001",
                    "drug_code": "D001",
                    "drug_name": "阿司匹林",
                    "dept_id": "D01",
                    "doctor_id": "DOC001",
                    "start_time": "2024-01-15 10:00:00",
                }
            )
            temp_path = f.name

        try:
            loader = CSVLoader(encoding="utf-8")
            data = loader.load(temp_path)
            assert len(data) == 1
            assert data[0]["order_id"] == "O001"
        finally:
            Path(temp_path).unlink()

    def test_load_csv_file_not_found(self):
        """测试文件不存在。"""
        loader = CSVLoader()
        with pytest.raises(DataLoadError):
            loader.load("nonexistent.csv")


class TestLoadOrders:
    """load_orders 函数测试。"""

    def test_load_orders_from_csv(self):
        """测试从 CSV 加载医嘱。"""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False, encoding="utf-8"
        ) as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "order_id",
                    "patient_id",
                    "patient_name",
                    "bed_no",
                    "drug_code",
                    "drug_name",
                    "dept_id",
                    "doctor_id",
                    "start_time",
                ],
            )
            writer.writeheader()
            writer.writerow(
                {
                    "order_id": "O001",
                    "patient_id": "P001",
                    "patient_name": "张三",
                    "bed_no": "001",
                    "drug_code": "D001",
                    "drug_name": "阿司匹林",
                    "dept_id": "D01",
                    "doctor_id": "DOC001",
                    "start_time": "2024-01-15 10:00:00",
                }
            )
            temp_path = f.name

        try:
            orders = load_orders(temp_path, validate=False)
            assert len(orders) == 1
            assert orders[0].order_id == "O001"
            assert orders[0].patient_name == "张三"
            assert orders[0].drug_name == "阿司匹林"
        finally:
            Path(temp_path).unlink()

    def test_load_orders_unsupported_format(self):
        """测试不支持的文件格式。"""
        with pytest.raises(DataLoadError):
            load_orders("test.txt")