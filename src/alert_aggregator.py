"""告警聚合与统计模块。

将检测结果聚合为科室/医生/药品维度的统计报表，生成汇总数据。
"""
from collections import defaultdict
from typing import Dict, List, Any

from src.models import StaleOrderAlert


def group_by_dept(alerts: List[StaleOrderAlert]) -> Dict[str, List[StaleOrderAlert]]:
    """按科室聚合告警数量。

    Args:
        alerts: 告警列表

    Returns:
        按 dept_id 分组的告警字典
    """
    result = defaultdict(list)
    for alert in alerts:
        # 从 old_order 获取科室信息（通过关联的 doctor_id 解析）
        # 简化：使用 doctor_id 前缀作为科室标识
        dept_key = alert.doctor_id[:3] if alert.doctor_id else "UNKNOWN"
        result[dept_key].append(alert)
    return dict(result)


def group_by_doctor(alerts: List[StaleOrderAlert]) -> Dict[str, List[StaleOrderAlert]]:
    """按责任医生聚合告警。

    Args:
        alerts: 告警列表

    Returns:
        按 doctor_id 分组的告警字典
    """
    result = defaultdict(list)
    for alert in alerts:
        result[alert.doctor_id].append(alert)
    return dict(result)


def group_by_drug(alerts: List[StaleOrderAlert]) -> Dict[str, List[StaleOrderAlert]]:
    """按药品聚合告警。

    Args:
        alerts: 告警列表

    Returns:
        按 drug_name 分组的告警字典
    """
    result = defaultdict(list)
    for alert in alerts:
        result[alert.drug_name].append(alert)
    return dict(result)


def calculate_alert_rate(alerts: List[StaleOrderAlert], total_orders: int) -> float:
    """计算告警率（告警数/总医嘱数）。

    Args:
        alerts: 告警列表
        total_orders: 总医嘱数

    Returns:
        告警率（百分比）
    """
    if total_orders == 0:
        return 0.0
    return len(alerts) / total_orders * 100


def get_top_alert_depts(
    alerts: List[StaleOrderAlert], top_n: int = 10
) -> List[Dict[str, Any]]:
    """返回告警数量最多的科室列表。

    Args:
        alerts: 告警列表
        top_n: 返回前 N 个

    Returns:
        包含科室ID和告警数量的字典列表，按告警数量降序排列
    """
    dept_alerts = group_by_dept(alerts)
    dept_counts = [
        {"dept_id": dept_id, "alert_count": len(alert_list)}
        for dept_id, alert_list in dept_alerts.items()
    ]
    dept_counts.sort(key=lambda x: x["alert_count"], reverse=True)
    return dept_counts[:top_n]


def get_top_alert_doctors(
    alerts: List[StaleOrderAlert], top_n: int = 10
) -> List[Dict[str, Any]]:
    """返回告警数量最多的医生列表。

    Args:
        alerts: 告警列表
        top_n: 返回前 N 个

    Returns:
        包含医生ID和告警数量的字典列表，按告警数量降序排列
    """
    doctor_alerts = group_by_doctor(alerts)
    doctor_counts = [
        {"doctor_id": doctor_id, "alert_count": len(alert_list)}
        for doctor_id, alert_list in doctor_alerts.items()
    ]
    doctor_counts.sort(key=lambda x: x["alert_count"], reverse=True)
    return doctor_counts[:top_n]


def get_top_alert_drugs(
    alerts: List[StaleOrderAlert], top_n: int = 10
) -> List[Dict[str, Any]]:
    """返回告警数量最多的药品列表。

    Args:
        alerts: 告警列表
        top_n: 返回前 N 个

    Returns:
        包含药品名和告警数量的字典列表，按告警数量降序排列
    """
    drug_alerts = group_by_drug(alerts)
    drug_counts = [
        {"drug_name": drug_name, "alert_count": len(alert_list)}
        for drug_name, alert_list in drug_alerts.items()
    ]
    drug_counts.sort(key=lambda x: x["alert_count"], reverse=True)
    return drug_counts[:top_n]


def get_alert_summary(alerts: List[StaleOrderAlert]) -> Dict[str, Any]:
    """返回全局统计摘要。

    Args:
        alerts: 告警列表

    Returns:
        包含各种统计信息的字典
    """
    patient_ids = set(a.patient_id for a in alerts)
    drug_names = set(a.drug_name for a in alerts)
    doctor_ids = set(a.doctor_id for a in alerts)

    return {
        "total_alerts": len(alerts),
        "patient_count": len(patient_ids),
        "drug_count": len(drug_names),
        "doctor_count": len(doctor_ids),
        "dept_count": len(group_by_dept(alerts)),
    }


def get_patient_alert_summary(
    alerts: List[StaleOrderAlert]
) -> Dict[str, List[StaleOrderAlert]]:
    """按患者聚合告警。

    Args:
        alerts: 告警列表

    Returns:
        按 patient_id 分组的告警字典
    """
    result = defaultdict(list)
    for alert in alerts:
        result[alert.patient_id].append(alert)
    return dict(result)