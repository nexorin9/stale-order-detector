"""医嘱老嘱未停检测器。

在住院HIS医嘱系统里，自动检测「同一患者同一药品开了新嘱但旧嘱未明确停止」的情况，
输出告警清单供护士长和管床医生复核，避免重复执行和计费错误。
"""

__version__ = "0.1.0"

from .models import Order, PatientOrderTimeline, StaleOrderAlert, TimelineGroup
from .data_loader import load_orders, CSVLoader, ExcelLoader, DataValidator
from .timeline_builder import build_patient_timeline
from .rule_engine import find_stale_orders, is_order_active, detect_stale_order
from .alert_aggregator import get_alert_summary, get_top_alert_depts
from .analyzer import Analyzer

__all__ = [
    # 版本
    "__version__",
    # 数据模型
    "Order",
    "PatientOrderTimeline",
    "StaleOrderAlert",
    "TimelineGroup",
    # 数据加载
    "load_orders",
    "CSVLoader",
    "ExcelLoader",
    "DataValidator",
    # 时间线构建
    "build_patient_timeline",
    # 规则引擎
    "find_stale_orders",
    "is_order_active",
    "detect_stale_order",
    # 告警聚合
    "get_alert_summary",
    "get_top_alert_depts",
    # 分析器
    "Analyzer",
]