"""数据导出模块。

实现将告警结果导出为 CSV、Excel、JSON 格式，支持自定义字段。
"""
import csv
import json
from pathlib import Path
from typing import List, Optional, Callable

from src.models import StaleOrderAlert
from src.exceptions import ExportError


# 可导出的字段列表
EXPORT_FIELDS = [
    "alert_id",
    "patient_id",
    "patient_name",
    "bed_no",
    "drug_name",
    "old_order_id",
    "old_order_start_time",
    "old_order_status",
    "new_order_id",
    "new_order_start_time",
    "doctor_id",
    "nurse_id",
    "alert_time",
    "reason",
]


def export_alerts_csv(
    alerts: List[StaleOrderAlert],
    output_path: str,
    fields: Optional[List[str]] = None,
) -> None:
    """导出告警为 CSV。

    Args:
        alerts: 告警列表
        output_path: 输出文件路径
        fields: 要导出的字段列表（默认全部）

    Raises:
        ExportError: 导出失败
    """
    if fields is None:
        fields = EXPORT_FIELDS

    try:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for alert in alerts:
                row = alert.to_dict()
                # 筛选指定字段
                filtered_row = {k: row.get(k, "") for k in fields}
                writer.writerow(filtered_row)

    except Exception as e:
        raise ExportError(f"导出CSV失败: {e}")


def export_alerts_json(
    alerts: List[StaleOrderAlert],
    output_path: str,
    fields: Optional[List[str]] = None,
) -> None:
    """导出告警为 JSON。

    Args:
        alerts: 告警列表
        output_path: 输出文件路径
        fields: 要导出的字段列表（默认全部）

    Raises:
        ExportError: 导出失败
    """
    if fields is None:
        fields = EXPORT_FIELDS

    try:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        data = []
        for alert in alerts:
            row = alert.to_dict()
            filtered_row = {k: row.get(k, "") for k in fields}
            data.append(filtered_row)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    except Exception as e:
        raise ExportError(f"导出JSON失败: {e}")


def export_alerts_excel(
    alerts: List[StaleOrderAlert],
    output_path: str,
    fields: Optional[List[str]] = None,
) -> None:
    """导出告警为 Excel（多sheet）。

    Args:
        alerts: 告警列表
        output_path: 输出文件路径
        fields: 要导出的字段列表（默认全部）

    Raises:
        ExportError: 导出失败
    """
    try:
        import openpyxl
    except ImportError:
        raise ExportError("需要安装 openpyxl 库: pip install openpyxl")

    if fields is None:
        fields = EXPORT_FIELDS

    try:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "告警列表"

        # 写入表头
        for col, field in enumerate(fields, 1):
            ws.cell(row=1, column=col, value=field)

        # 写入数据
        for row_idx, alert in enumerate(alerts, 2):
            row_data = alert.to_dict()
            for col_idx, field in enumerate(fields, 1):
                value = row_data.get(field, "")
                # 处理 datetime 对象
                if hasattr(value, "strftime"):
                    value = value.strftime("%Y-%m-%d %H:%M:%S")
                ws.cell(row=row_idx, column=col_idx, value=value)

        wb.save(output_path)

    except Exception as e:
        raise ExportError(f"导出Excel失败: {e}")


def export_summary_csv(
    summary: dict,
    output_path: str,
) -> None:
    """导出统计摘要为 CSV。

    Args:
        summary: 统计摘要字典
        output_path: 输出文件路径

    Raises:
        ExportError: 导出失败
    """
    try:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["指标", "值"])
            for key, value in summary.items():
                writer.writerow([key, value])

    except Exception as e:
        raise ExportError(f"导出摘要CSV失败: {e}")


def get_export_fields() -> List[str]:
    """返回可导出字段列表。

    Returns:
        字段名列表
    """
    return EXPORT_FIELDS.copy()


def filter_export_fields(
    alert: StaleOrderAlert,
    fields: List[str],
) -> dict:
    """筛选导出的字段。

    Args:
        alert: 告警对象
        fields: 要导出的字段列表

    Returns:
        筛选后的字典
    """
    row = alert.to_dict()
    return {k: row.get(k, "") for k in fields}