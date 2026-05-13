"""规则引擎单元测试。"""
from datetime import datetime, timedelta

import pytest

from src.models import Order, PatientOrderTimeline, TimelineGroup
from src.rule_engine import (
    is_order_active,
    detect_stale_order,
    find_stale_orders_in_timeline,
    find_stale_orders,
    check_time_overlap,
    ORDER_STATUS_NEW,
    ORDER_STATUS_EXECUTING,
    ORDER_STATUS_COMPLETED,
    ORDER_STATUS_CANCELLED,
)


def make_order(
    order_id,
    patient_id,
    drug_code="D001",
    drug_name="阿司匹林",
    start_time=None,
    end_time=None,
    status=ORDER_STATUS_NEW,
):
    """辅助函数：创建医嘱对象。"""
    if start_time is None:
        start_time = datetime(2024, 1, 15, 8, 0)
    return Order(
        order_id=order_id,
        patient_id=patient_id,
        patient_name="张三",
        bed_no="A001",
        drug_code=drug_code,
        drug_name=drug_name,
        dept_id="D01",
        doctor_id="DOC001",
        start_time=start_time,
        end_time=end_time,
        status=status,
    )


class TestIsOrderActive:
    """测试 is_order_active 函数。"""

    def test_active_no_end_time(self):
        """测试无结束时间且状态为执行中。"""
        order = make_order("O001", "P001", status=ORDER_STATUS_EXECUTING)
        assert is_order_active(order) is True

    def test_active_status_new(self):
        """测试状态为新开。"""
        order = make_order("O001", "P001", status=ORDER_STATUS_NEW)
        assert is_order_active(order) is True

    def test_inactive_has_end_time(self):
        """测试有结束时间则不活跃。"""
        order = make_order(
            "O001", "P001",
            end_time=datetime(2024, 1, 15, 18, 0),
            status=ORDER_STATUS_EXECUTING
        )
        assert is_order_active(order) is False

    def test_inactive_status_completed(self):
        """测试已完成状态。"""
        order = make_order("O001", "P001", status=ORDER_STATUS_COMPLETED)
        assert is_order_active(order) is False

    def test_inactive_status_cancelled(self):
        """测试已取消状态。"""
        order = make_order("O001", "P001", status=ORDER_STATUS_CANCELLED)
        assert is_order_active(order) is False


class TestDetectStaleOrder:
    """测试 detect_stale_order 函数。"""

    def test_no_alert_old_not_active(self):
        """测试旧嘱已停止，不触发告警。"""
        old = make_order(
            "O001", "P001",
            start_time=datetime(2024, 1, 15, 8, 0),
            end_time=datetime(2024, 1, 15, 12, 0),
        )
        new = make_order(
            "O002", "P001",
            start_time=datetime(2024, 1, 15, 14, 0),
        )
        is_stale, reason = detect_stale_order(old, new)
        assert is_stale is False
        assert reason == ""

    def test_alert_stale_order(self):
        """测试老嘱未停，触发告警。"""
        old = make_order(
            "O001", "P001",
            start_time=datetime(2024, 1, 15, 8, 0),
        )
        new = make_order(
            "O002", "P001",
            start_time=datetime(2024, 1, 15, 14, 0),
        )
        is_stale, reason = detect_stale_order(old, new)
        assert is_stale is True
        assert "O001" in reason
        assert "O002" in reason

    def test_no_alert_new_before_old(self):
        """测试新嘱开始时间早于旧嘱，不触发告警。"""
        old = make_order(
            "O001", "P001",
            start_time=datetime(2024, 1, 15, 14, 0),
        )
        new = make_order(
            "O002", "P001",
            start_time=datetime(2024, 1, 15, 8, 0),
        )
        is_stale, reason = detect_stale_order(old, new)
        assert is_stale is False


class TestFindStaleOrdersInTimeline:
    """测试 find_stale_orders_in_timeline 函数。"""

    def test_single_stale_order(self):
        """测试单一老嘱未停场景。"""
        timeline = TimelineGroup(
            patient_id="P001",
            drug_code="D001",
            drug_name="阿司匹林",
        )
        timeline.add_order(make_order(
            "O001", "P001", start_time=datetime(2024, 1, 15, 8, 0)
        ))
        timeline.add_order(make_order(
            "O002", "P001", start_time=datetime(2024, 1, 15, 14, 0)
        ))

        alerts = find_stale_orders_in_timeline(timeline)
        assert len(alerts) == 1
        assert alerts[0].old_order_id == "O001"
        assert alerts[0].new_order_id == "O002"

    def test_no_alert_all_stopped(self):
        """测试所有医嘱都已停止，不触发告警。"""
        timeline = TimelineGroup(
            patient_id="P001",
            drug_code="D001",
            drug_name="阿司匹林",
        )
        timeline.add_order(make_order(
            "O001", "P001",
            start_time=datetime(2024, 1, 15, 8, 0),
            end_time=datetime(2024, 1, 15, 12, 0),
        ))
        timeline.add_order(make_order(
            "O002", "P001",
            start_time=datetime(2024, 1, 15, 14, 0),
            end_time=datetime(2024, 1, 15, 18, 0),
        ))

        alerts = find_stale_orders_in_timeline(timeline)
        assert len(alerts) == 0

    def test_multiple_orders(self):
        """测试多条医嘱的复杂场景。"""
        timeline = TimelineGroup(
            patient_id="P001",
            drug_code="D001",
            drug_name="阿司匹林",
        )
        # 3个未停止的医嘱，后两个都会触发告警
        timeline.add_order(make_order(
            "O001", "P001", start_time=datetime(2024, 1, 15, 8, 0)
        ))
        timeline.add_order(make_order(
            "O002", "P001", start_time=datetime(2024, 1, 15, 10, 0)
        ))
        timeline.add_order(make_order(
            "O003", "P001", start_time=datetime(2024, 1, 15, 12, 0)
        ))

        alerts = find_stale_orders_in_timeline(timeline)
        # O002和O003都会对O001触发告警（O001是最旧嘱，O002/O003都算新嘱）
        # 注意：O002不会对O003触发告警，因为O002本身也是"新嘱"而非"最旧嘱"
        assert len(alerts) == 3


class TestCheckTimeOverlap:
    """测试 check_time_overlap 函数。"""

    def test_overlap_both_no_end(self):
        """测试两者都无结束时间。"""
        o1 = make_order("O001", "P001", start_time=datetime(2024, 1, 15, 8, 0))
        o2 = make_order("O002", "P001", start_time=datetime(2024, 1, 15, 10, 0))
        # 新嘱开始时间在旧嘱开始时间之后
        assert check_time_overlap(o1, o2) is True

    def test_no_overlap_one_ended(self):
        """测试一个已结束。"""
        o1 = make_order(
            "O001", "P001",
            start_time=datetime(2024, 1, 15, 8, 0),
            end_time=datetime(2024, 1, 15, 10, 0),
        )
        o2 = make_order(
            "O002", "P001",
            start_time=datetime(2024, 1, 15, 12, 0),
        )
        assert check_time_overlap(o1, o2) is False

    def test_overlap_both_ended(self):
        """测试两者都有结束时间且重叠。"""
        o1 = make_order(
            "O001", "P001",
            start_time=datetime(2024, 1, 15, 8, 0),
            end_time=datetime(2024, 1, 15, 12, 0),
        )
        o2 = make_order(
            "O002", "P001",
            start_time=datetime(2024, 1, 15, 10, 0),
            end_time=datetime(2024, 1, 15, 14, 0),
        )
        assert check_time_overlap(o1, o2) is True