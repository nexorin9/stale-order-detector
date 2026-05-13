"""医嘱时间线构建器模块。

按患者+药品分组的时间线构建器，将零散的医嘱记录组织成时间线序列。
"""
from datetime import datetime
from typing import Dict, List, Optional

from src.models import Order, PatientOrderTimeline, TimelineGroup


def build_patient_timeline(orders: List[Order]) -> Dict[str, PatientOrderTimeline]:
    """构建患者医嘱时间线。

    Args:
        orders: 所有医嘱列表

    Returns:
        按 patient_id 索引的 PatientOrderTimeline 字典
    """
    timelines: Dict[str, PatientOrderTimeline] = {}

    for order in orders:
        if order.patient_id not in timelines:
            timelines[order.patient_id] = PatientOrderTimeline(
                patient_id=order.patient_id,
                patient_name=order.patient_name,
                bed_no=order.bed_no,
                dept_id=order.dept_id,
            )
        timelines[order.patient_id].add_order(order)

    return timelines


def sort_timeline(orders: List[Order]) -> List[Order]:
    """对同一药品的多个医嘱按开始时间排序。

    Args:
        orders: 同一患者的同一药品医嘱列表

    Returns:
        按 start_time 排序的医嘱列表
    """
    return sorted(orders, key=lambda o: o.start_time)


def get_timeline_summary(timeline: PatientOrderTimeline) -> Dict[str, any]:
    """返回时间线摘要。

    Args:
        timeline: 患者时间线对象

    Returns:
        包含摘要信息的字典
    """
    drug_summaries = []
    for drug_code, group in timeline.drug_timelines.items():
        drug_summaries.append(group.get_summary())

    return {
        "patient_id": timeline.patient_id,
        "patient_name": timeline.patient_name,
        "bed_no": timeline.bed_no,
        "dept_id": timeline.dept_id,
        "drug_count": len(timeline.drug_timelines),
        "total_orders": sum(len(g.orders) for g in timeline.drug_timelines.values()),
        "drug_summaries": drug_summaries,
    }


def get_patient_timeline_for_drug(
    timeline: PatientOrderTimeline, drug_code: str
) -> Optional[TimelineGroup]:
    """获取患者特定药品的时间线。

    Args:
        timeline: 患者时间线对象
        drug_code: 药品编码

    Returns:
        TimelineGroup 或 None（如果该药品无记录）
    """
    return timeline.drug_timelines.get(drug_code)


def get_all_drug_codes(timeline: PatientOrderTimeline) -> List[str]:
    """获取患者使用过的所有药品编码。

    Args:
        timeline: 患者时间线对象

    Returns:
        药品编码列表
    """
    return timeline.get_drug_codes()


def get_orders_in_range(
    orders: List[Order],
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
) -> List[Order]:
    """获取指定时间范围内的医嘱。

    Args:
        orders: 医嘱列表
        start_time: 开始时间（包含）
        end_time: 结束时间（包含）

    Returns:
        在时间范围内的医嘱列表
    """
    result = []
    for order in orders:
        if start_time and order.start_time < start_time:
            continue
        if end_time and order.start_time > end_time:
            continue
        result.append(order)
    return result