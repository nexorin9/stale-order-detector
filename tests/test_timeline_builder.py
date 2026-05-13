"""时间线构建器单元测试。"""
from datetime import datetime, timedelta

import pytest

from src.models import Order, PatientOrderTimeline, TimelineGroup
from src.timeline_builder import (
    build_patient_timeline,
    sort_timeline,
    get_timeline_summary,
    get_patient_timeline_for_drug,
    get_all_drug_codes,
    get_orders_in_range,
)


def make_order(
    order_id,
    patient_id,
    patient_name,
    bed_no,
    drug_code,
    drug_name,
    start_time,
    end_time=None,
    status=0,
):
    """辅助函数：创建医嘱对象。"""
    return Order(
        order_id=order_id,
        patient_id=patient_id,
        patient_name=patient_name,
        bed_no=bed_no,
        drug_code=drug_code,
        drug_name=drug_name,
        dept_id="D01",
        doctor_id="DOC001",
        start_time=start_time,
        end_time=end_time,
        status=status,
    )


class TestBuildPatientTimeline:
    """测试 build_patient_timeline 函数。"""

    def test_build_single_patient(self):
        """测试单个患者时间线构建。"""
        orders = [
            make_order("O001", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 8, 0)),
            make_order("O002", "P001", "张三", "A001", "D002", "感冒灵", datetime(2024, 1, 15, 9, 0)),
        ]
        timelines = build_patient_timeline(orders)
        assert "P001" in timelines
        assert len(timelines["P001"].drug_timelines) == 2

    def test_build_multiple_patients(self):
        """测试多个患者时间线构建。"""
        orders = [
            make_order("O001", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 8, 0)),
            make_order("O002", "P002", "李四", "B001", "D001", "阿司匹林", datetime(2024, 1, 15, 8, 0)),
        ]
        timelines = build_patient_timeline(orders)
        assert len(timelines) == 2

    def test_build_same_drug_grouping(self):
        """测试同一患者同一药品的分组。"""
        orders = [
            make_order("O001", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 8, 0)),
            make_order("O002", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 10, 0)),
        ]
        timelines = build_patient_timeline(orders)
        assert "D001" in timelines["P001"].drug_timelines
        assert len(timelines["P001"].drug_timelines["D001"].orders) == 2


class TestSortTimeline:
    """测试 sort_timeline 函数。"""

    def test_sort_by_start_time(self):
        """测试按开始时间排序。"""
        o1 = make_order("O001", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 10, 0))
        o2 = make_order("O002", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 8, 0))
        o3 = make_order("O003", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 9, 0))

        sorted_orders = sort_timeline([o1, o2, o3])
        assert sorted_orders[0].order_id == "O002"
        assert sorted_orders[1].order_id == "O003"
        assert sorted_orders[2].order_id == "O001"

    def test_sort_empty_list(self):
        """测试空列表。"""
        assert sort_timeline([]) == []


class TestGetTimelineSummary:
    """测试 get_timeline_summary 函数。"""

    def test_get_summary(self):
        """测试获取摘要。"""
        orders = [
            make_order("O001", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 8, 0)),
            make_order("O002", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 10, 0)),
            make_order("O003", "P001", "张三", "A001", "D002", "感冒灵", datetime(2024, 1, 15, 9, 0)),
        ]
        timelines = build_patient_timeline(orders)
        summary = get_timeline_summary(timelines["P001"])

        assert summary["patient_id"] == "P001"
        assert summary["patient_name"] == "张三"
        assert summary["drug_count"] == 2
        assert summary["total_orders"] == 3


class TestGetOrdersInRange:
    """测试 get_orders_in_range 函数。"""

    def test_orders_in_range(self):
        """测试时间范围内的医嘱。"""
        orders = [
            make_order("O001", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 8, 0)),
            make_order("O002", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 12, 0)),
            make_order("O003", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 18, 0)),
        ]

        result = get_orders_in_range(
            orders,
            start_time=datetime(2024, 1, 15, 10, 0),
            end_time=datetime(2024, 1, 15, 15, 0),
        )

        assert len(result) == 1
        assert result[0].order_id == "O002"

    def test_orders_empty_range(self):
        """测试无匹配范围。"""
        orders = [
            make_order("O001", "P001", "张三", "A001", "D001", "阿司匹林", datetime(2024, 1, 15, 8, 0)),
        ]
        result = get_orders_in_range(
            orders,
            start_time=datetime(2024, 1, 16, 0, 0),
            end_time=datetime(2024, 1, 16, 23, 59),
        )
        assert len(result) == 0