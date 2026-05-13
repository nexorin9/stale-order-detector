"""输出格式化模块。

支持控制台彩色输出、CSV、JSON、Excel 格式。
"""
import csv
import json
from datetime import datetime
from typing import List, Any, Dict

from src.models import StaleOrderAlert


class ConsoleFormatter:
    """控制台彩色输出格式化器。"""

    # ANSI 颜色码
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    BOLD = "\033[1m"
    RESET = "\033[0m"

    @classmethod
    def format_alert(cls, alert: StaleOrderAlert) -> str:
        """格式化单条告警为彩色输出。

        Args:
            alert: 告警对象

        Returns:
            格式化字符串
        """
        return (
            f"{cls.YELLOW}{cls.BOLD}[告警]{cls.RESET} "
            f"{cls.BLUE}患者:{cls.RESET} {alert.patient_name}({alert.bed_no}) "
            f"{cls.BLUE}药品:{cls.RESET} {alert.drug_name} "
            f"{cls.RED}旧嘱:{cls.RESET} {alert.old_order_id} "
            f"{cls.RED}新嘱:{cls.RESET} {alert.new_order_id} "
            f"{cls.GREEN}医生:{cls.RESET} {alert.doctor_id}"
        )

    @classmethod
    def format_summary(cls, summary: Dict[str, Any]) -> str:
        """格式化统计摘要。

        Args:
            summary: 摘要字典

        Returns:
            格式化字符串
        """
        lines = [
            f"{cls.BOLD}=== 告警统计摘要 ==={cls.RESET}",
            f"  总告警数: {cls.YELLOW}{summary.get('total_alerts', 0)}{cls.RESET}",
            f"  涉及患者: {summary.get('patient_count', 0)}",
            f"  涉及药品: {summary.get('drug_count', 0)}",
            f"  涉及医生: {summary.get('doctor_count', 0)}",
        ]
        return "\n".join(lines)


class TableFormatter:
    """表格形式输出格式化器。"""

    @staticmethod
    def format_alerts_table(alerts: List[StaleOrderAlert]) -> str:
        """格式化告警列表为表格。

        Args:
            alerts: 告警列表

        Returns:
            表格字符串
        """
        if not alerts:
            return "没有告警记录"

        # 表头
        header = (
            f"{'患者':<8} {'床号':<6} {'药品':<15} "
            f"{'旧嘱ID':<10} {'新嘱ID':<10} {'医生':<10}"
        )
        separator = "-" * len(header)

        # 数据行
        rows = []
        for alert in alerts:
            row = (
                f"{alert.patient_name:<8} {alert.bed_no:<6} "
                f"{alert.drug_name[:12]:<15} "
                f"{alert.old_order_id:<10} {alert.new_order_id:<10} "
                f"{alert.doctor_id:<10}"
            )
            rows.append(row)

        return "\n".join([header, separator] + rows)


class CSVFormatter:
    """CSV 格式化器。"""

    @staticmethod
    def format(alerts: List[StaleOrderAlert]) -> str:
        """将告警列表格式化为 CSV 字符串。

        Args:
            alerts: 告警列表

        Returns:
            CSV 字符串
        """
        import io
        output = io.StringIO()
        fieldnames = [
            "alert_id", "patient_id", "patient_name", "bed_no",
            "drug_name", "old_order_id", "old_order_start_time",
            "new_order_id", "new_order_start_time", "doctor_id", "reason",
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for alert in alerts:
            row = alert.to_dict()
            writer.writerow({k: row.get(k, "") for k in fieldnames})
        return output.getvalue()


class JSONFormatter:
    """JSON 格式化器。"""

    @staticmethod
    def format(alerts: List[StaleOrderAlert]) -> str:
        """将告警列表格式化为 JSON 字符串。

        Args:
            alerts: 告警列表

        Returns:
            JSON 字符串
        """
        data = [alert.to_dict() for alert in alerts]
        return json.dumps(data, ensure_ascii=False, indent=2)


class ExcelFormatter:
    """Excel 格式化器。"""

    @staticmethod
    def format(alerts: List[StaleOrderAlert], output_path: str) -> None:
        """将告警列表导出为 Excel。

        Args:
            alerts: 告警列表
            output_path: 输出文件路径

        Raises:
            ImportError: 缺少 openpyxl
        """
        try:
            import openpyxl
        except ImportError:
            raise ImportError("需要安装 openpyxl: pip install openpyxl")

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "告警列表"

        fieldnames = [
            "alert_id", "patient_id", "patient_name", "bed_no",
            "drug_name", "old_order_id", "old_order_start_time",
            "new_order_id", "new_order_start_time", "doctor_id", "reason",
        ]

        # 表头
        for col, field in enumerate(fieldnames, 1):
            ws.cell(row=1, column=col, value=field)

        # 数据
        for row_idx, alert in enumerate(alerts, 2):
            row_data = alert.to_dict()
            for col_idx, field in enumerate(fieldnames, 1):
                value = row_data.get(field, "")
                if hasattr(value, "strftime"):
                    value = value.strftime("%Y-%m-%d %H:%M:%S")
                ws.cell(row=row_idx, column=col_idx, value=value)

        wb.save(output_path)


def format_alert(alert: StaleOrderAlert, format_type: str = "console") -> str:
    """格式化单条告警。

    Args:
        alert: 告警对象
        format_type: 格式类型 (console, simple)

    Returns:
        格式化字符串
    """
    if format_type == "console":
        return ConsoleFormatter.format_alert(alert)
    elif format_type == "simple":
        return f"[{alert.patient_name}] {alert.drug_name}: {alert.old_order_id} -> {alert.new_order_id}"
    else:
        return str(alert)


def format_summary(summary: Dict[str, Any], format_type: str = "console") -> str:
    """格式化统计摘要。

    Args:
        summary: 摘要字典
        format_type: 格式类型

    Returns:
        格式化字符串
    """
    if format_type == "console":
        return ConsoleFormatter.format_summary(summary)
    else:
        lines = [f"{k}: {v}" for k, v in summary.items()]
        return "\n".join(lines)