"""格式化器单元测试。"""
from datetime import datetime

import pytest

from src.models import StaleOrderAlert
from src.formatters import (
    ConsoleFormatter,
    TableFormatter,
    CSVFormatter,
    JSONFormatter,
    format_alert,
    format_summary,
)


def make_alert(
    alert_id="A001",
    patient_id="P001",
    patient_name="张三",
    bed_no="A001",
    drug_name="阿司匹林",
    old_order_id="O001",
    new_order_id="O002",
    doctor_id="DOC001",
):
    """辅助函数：创建告警对象。"""
    return StaleOrderAlert(
        alert_id=alert_id,
        patient_id=patient_id,
        patient_name=patient_name,
        bed_no=bed_no,
        drug_name=drug_name,
        old_order_id=old_order_id,
        old_order_start_time=datetime(2024, 1, 15, 8, 0),
        old_order_status=1,
        new_order_id=new_order_id,
        new_order_start_time=datetime(2024, 1, 15, 14, 0),
        doctor_id=doctor_id,
        reason="测试原因",
    )


class TestConsoleFormatter:
    """测试 ConsoleFormatter 类。"""

    def test_format_alert(self):
        """测试告警格式化。"""
        alert = make_alert()
        formatted = ConsoleFormatter.format_alert(alert)
        assert "张三" in formatted
        assert "阿司匹林" in formatted
        assert "O001" in formatted
        assert "O002" in formatted

    def test_format_summary(self):
        """测试摘要格式化。"""
        summary = {
            "total_alerts": 10,
            "patient_count": 5,
            "drug_count": 3,
            "doctor_count": 4,
        }
        formatted = ConsoleFormatter.format_summary(summary)
        assert "10" in formatted
        assert "5" in formatted


class TestTableFormatter:
    """测试 TableFormatter 类。"""

    def test_format_alerts_table(self):
        """测试表格格式化。"""
        alerts = [make_alert(), make_alert(alert_id="A002")]
        formatted = TableFormatter.format_alerts_table(alerts)
        assert "张三" in formatted
        assert "阿司匹林" in formatted

    def test_empty_table(self):
        """测试空表格。"""
        formatted = TableFormatter.format_alerts_table([])
        assert "没有告警记录" in formatted


class TestCSVFormatter:
    """测试 CSVFormatter 类。"""

    def test_format(self):
        """测试 CSV 格式化。"""
        alerts = [make_alert()]
        csv = CSVFormatter.format(alerts)
        assert "alert_id" in csv
        assert "patient_name" in csv
        assert "张三" in csv


class TestJSONFormatter:
    """测试 JSONFormatter 类。"""

    def test_format(self):
        """测试 JSON 格式化。"""
        alerts = [make_alert()]
        json_str = JSONFormatter.format(alerts)
        assert "alert_id" in json_str
        assert "张三" in json_str


class TestFormatFunctions:
    """测试格式化函数。"""

    def test_format_alert_console(self):
        """测试 console 格式。"""
        alert = make_alert()
        result = format_alert(alert, "console")
        assert "张三" in result

    def test_format_alert_simple(self):
        """测试 simple 格式。"""
        alert = make_alert()
        result = format_alert(alert, "simple")
        assert "张三" in result

    def test_format_summary(self):
        """测试摘要格式化函数。"""
        summary = {"total_alerts": 5}
        result = format_summary(summary, "console")
        assert "5" in result