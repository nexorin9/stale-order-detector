"""导出器单元测试。"""
import csv
import json
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from src.models import StaleOrderAlert
from src.exporter import (
    export_alerts_csv,
    export_alerts_json,
    get_export_fields,
    filter_export_fields,
)


def make_alert(
    alert_id="A001",
    patient_id="P001",
    patient_name="张三",
    bed_no="A001",
    drug_name="阿司匹林",
):
    """辅助函数：创建告警对象。"""
    return StaleOrderAlert(
        alert_id=alert_id,
        patient_id=patient_id,
        patient_name=patient_name,
        bed_no=bed_no,
        drug_name=drug_name,
        old_order_id="O001",
        old_order_start_time=datetime(2024, 1, 15, 8, 0),
        old_order_status=1,
        new_order_id="O002",
        new_order_start_time=datetime(2024, 1, 15, 14, 0),
        doctor_id="DOC001",
        reason="测试原因",
    )


class TestExportAlertsCSV:
    """测试 export_alerts_csv 函数。"""

    def test_export_csv(self):
        """测试 CSV 导出。"""
        alerts = [make_alert(), make_alert(alert_id="A002")]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False
        ) as f:
            temp_path = f.name

        try:
            export_alerts_csv(alerts, temp_path)
            assert Path(temp_path).exists()

            with open(temp_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                assert len(rows) == 2
                assert rows[0]["patient_name"] == "张三"
        finally:
            Path(temp_path).unlink()

    def test_export_csv_with_fields(self):
        """测试指定字段导出。"""
        alerts = [make_alert()]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False
        ) as f:
            temp_path = f.name

        try:
            fields = ["alert_id", "patient_name", "drug_name"]
            export_alerts_csv(alerts, temp_path, fields=fields)

            with open(temp_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                assert len(rows) == 1
                assert "alert_id" in rows[0]
                assert "patient_name" in rows[0]
        finally:
            Path(temp_path).unlink()


class TestExportAlertsJSON:
    """测试 export_alerts_json 函数。"""

    def test_export_json(self):
        """测试 JSON 导出。"""
        alerts = [make_alert()]
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as f:
            temp_path = f.name

        try:
            export_alerts_json(alerts, temp_path)
            assert Path(temp_path).exists()

            with open(temp_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                assert len(data) == 1
                assert data[0]["patient_name"] == "张三"
        finally:
            Path(temp_path).unlink()


class TestGetExportFields:
    """测试 get_export_fields 函数。"""

    def test_get_fields(self):
        """测试获取字段列表。"""
        fields = get_export_fields()
        assert isinstance(fields, list)
        assert "alert_id" in fields
        assert "patient_name" in fields
        assert "drug_name" in fields


class TestFilterExportFields:
    """测试 filter_export_fields 函数。"""

    def test_filter_fields(self):
        """测试字段筛选。"""
        alert = make_alert()
        fields = ["alert_id", "patient_name", "drug_name"]
        filtered = filter_export_fields(alert, fields)

        assert len(filtered) == 3
        assert "alert_id" in filtered
        assert "patient_name" in filtered
        assert "drug_name" in filtered
        assert filtered["patient_name"] == "张三"