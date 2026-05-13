"""告警聚合器单元测试。"""
from datetime import datetime

import pytest

from src.models import StaleOrderAlert
from src.alert_aggregator import (
    group_by_dept,
    group_by_doctor,
    group_by_drug,
    calculate_alert_rate,
    get_top_alert_depts,
    get_top_alert_doctors,
    get_top_alert_drugs,
    get_alert_summary,
    get_patient_alert_summary,
)


def make_alert(
    alert_id,
    patient_id,
    patient_name,
    bed_no,
    drug_name,
    doctor_id,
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
        doctor_id=doctor_id,
    )


class TestGroupByDept:
    """测试 group_by_dept 函数。"""

    def test_group_by_dept(self):
        """测试按科室分组。"""
        alerts = [
            make_alert("A001", "P001", "张三", "A001", "阿司匹林", "DOC001"),
            make_alert("A002", "P002", "李四", "B001", "阿司匹林", "DOC002"),
        ]
        grouped = group_by_dept(alerts)
        # 按 doctor_id 前3位分组
        assert len(grouped) >= 1


class TestGroupByDoctor:
    """测试 group_by_doctor 函数。"""

    def test_group_by_doctor(self):
        """测试按医生分组。"""
        alerts = [
            make_alert("A001", "P001", "张三", "A001", "阿司匹林", "DOC001"),
            make_alert("A002", "P002", "李四", "B001", "阿司匹林", "DOC001"),
        ]
        grouped = group_by_doctor(alerts)
        assert "DOC001" in grouped
        assert len(grouped["DOC001"]) == 2


class TestGroupByDrug:
    """测试 group_by_drug 函数。"""

    def test_group_by_drug(self):
        """测试按药品分组。"""
        alerts = [
            make_alert("A001", "P001", "张三", "A001", "阿司匹林", "DOC001"),
            make_alert("A002", "P002", "李四", "B001", "感冒灵", "DOC001"),
        ]
        grouped = group_by_drug(alerts)
        assert "阿司匹林" in grouped
        assert "感冒灵" in grouped
        assert len(grouped["阿司匹林"]) == 1


class TestCalculateAlertRate:
    """测试 calculate_alert_rate 函数。"""

    def test_alert_rate(self):
        """测试告警率计算。"""
        alerts = [make_alert("A001", "P001", "张三", "A001", "阿司匹林", "DOC001")]
        rate = calculate_alert_rate(alerts, 100)
        assert rate == 1.0

    def test_zero_orders(self):
        """测试总医嘱为0的情况。"""
        rate = calculate_alert_rate([], 0)
        assert rate == 0.0


class TestGetAlertSummary:
    """测试 get_alert_summary 函数。"""

    def test_summary(self):
        """测试摘要统计。"""
        alerts = [
            make_alert("A001", "P001", "张三", "A001", "阿司匹林", "DOC001"),
            make_alert("A002", "P002", "李四", "B001", "阿司匹林", "DOC002"),
        ]
        summary = get_alert_summary(alerts)
        assert summary["total_alerts"] == 2
        assert summary["patient_count"] == 2
        assert summary["doctor_count"] == 2
        assert summary["drug_count"] == 1