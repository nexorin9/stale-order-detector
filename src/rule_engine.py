"""老嘱未停检测规则引擎模块。

实现核心规则引擎：检测同一患者同一药品，新嘱开始执行但旧嘱尚未明确停止的情况。
"""
from datetime import datetime
from typing import List, Optional, Tuple

from src.models import Order, PatientOrderTimeline, StaleOrderAlert, TimelineGroup


# 医嘱状态常量
ORDER_STATUS_NEW = 0       # 新开
ORDER_STATUS_EXECUTING = 1  # 执行中
ORDER_STATUS_COMPLETED = 2  # 已完成
ORDER_STATUS_CANCELLED = 3   # 已取消


def is_order_active(order: Order) -> bool:
    """判断医嘱是否仍处于活跃状态。

    活跃条件：end_time 为空且 status 非已完成/已取消

    Args:
        order: 医嘱对象

    Returns:
        是否活跃
    """
    if order.end_time is not None:
        return False
    if order.status in (ORDER_STATUS_COMPLETED, ORDER_STATUS_CANCELLED):
        return False
    return True


def detect_stale_order(
    old_order: Order, new_order: Order
) -> Tuple[bool, str]:
    """单条检测，给定新旧嘱对，判断是否触发告警。

    Args:
        old_order: 旧医嘱
        new_order: 新医嘱

    Returns:
        (是否告警, 告警原因)
    """
    # 旧嘱必须是活跃的
    if not is_order_active(old_order):
        return False, ""

    # 新嘱开始时间必须晚于旧嘱开始时间
    if new_order.start_time <= old_order.start_time:
        return False, ""

    # 触发告警
    return True, get_stale_order_reason(old_order, new_order)


def get_stale_order_reason(old_order: Order, new_order: Order) -> str:
    """返回告警原因描述。

    Args:
        old_order: 旧医嘱
        new_order: 新医嘱

    Returns:
        告警原因字符串
    """
    reason = f"旧嘱（{old_order.order_id}，开始于{old_order.start_time.strftime('%m-%d %H:%M')}）未停止"
    reason += f"，又开具了新嘱（{new_order.order_id}，{new_order.start_time.strftime('%m-%d %H:%M')}）"
    return reason


def find_stale_orders_in_timeline(timeline: TimelineGroup) -> List[StaleOrderAlert]:
    """在单个药品时间线中检测老嘱未停。

    Args:
        timeline: 单个药品的时间线组

    Returns:
        告警列表
    """
    alerts = []
    orders = timeline.orders

    for i, new_order in enumerate(orders):
        for j, old_order in enumerate(orders[:i]):
            is_stale, reason = detect_stale_order(old_order, new_order)
            if is_stale:
                alert = StaleOrderAlert(
                    alert_id=f"ALERT-{old_order.order_id}-{new_order.order_id}",
                    patient_id=timeline.patient_id,
                    patient_name="",  # 后续填充
                    bed_no="",  # 后续填充
                    drug_name=timeline.drug_name,
                    old_order_id=old_order.order_id,
                    old_order_start_time=old_order.start_time,
                    old_order_status=old_order.status,
                    new_order_id=new_order.order_id,
                    new_order_start_time=new_order.start_time,
                    doctor_id=new_order.doctor_id,
                    reason=reason,
                )
                alerts.append(alert)

    return alerts


def find_stale_orders(
    patient_timelines: dict,
) -> List[StaleOrderAlert]:
    """核心检测逻辑，遍历所有患者时间线找出老嘱未停情况。

    Args:
        patient_timelines: 按 patient_id 索引的 PatientOrderTimeline 字典

    Returns:
        所有告警列表
    """
    all_alerts = []

    for patient_id, timeline in patient_timelines.items():
        for drug_code, drug_timeline in timeline.drug_timelines.items():
            # 填充患者信息
            drug_timeline: TimelineGroup
            alerts = find_stale_orders_in_timeline(drug_timeline)
            for alert in alerts:
                alert.patient_name = timeline.patient_name
                alert.bed_no = timeline.bed_no
            all_alerts.extend(alerts)

    return all_alerts


def check_time_overlap(order1: Order, order2: Order) -> bool:
    """检查两个医嘱的时间是否有重叠。

    Args:
        order1: 医嘱1
        order2: 医嘱2

    Returns:
        是否有时间重叠
    """
    # 如果两者都没结束时间，基于开始时间判断是否有时间交叉
    if order1.end_time is None and order2.end_time is None:
        # 两者都没结束时间，以开始时间判断是否有重叠风险
        # 时间重叠当：新嘱开始时间在旧嘱开始时间之后（隐含重叠）
        return order1.start_time <= order2.start_time
    elif order1.end_time is None:
        # order1 未结束，order2 已结束：order2 开始时间在 order1 开始之后即可能有重叠
        return order2.start_time >= order1.start_time
    elif order2.end_time is None:
        # order1 已结束，order2 未结束：order1 开始时间在 order2 开始之后即可能有重叠
        return order1.start_time >= order2.start_time

    # 两者都有结束时间
    return (
        order1.start_time < order2.end_time and order2.start_time < order1.end_time
    )