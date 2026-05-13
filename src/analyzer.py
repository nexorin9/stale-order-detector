"""分析主引擎模块。

整合数据加载、时间线构建、规则检测、告警聚合为完整的分析流程。
"""
import time
from pathlib import Path
from typing import List, Optional, Dict, Any

from src.data_loader import load_orders
from src.timeline_builder import build_patient_timeline
from src.rule_engine import find_stale_orders
from src.alert_aggregator import get_alert_summary, get_top_alert_depts, get_top_alert_doctors, get_top_alert_drugs
from src.models import Order, StaleOrderAlert
from src.exceptions import AnalysisError


class Analyzer:
    """分析器类：整合所有模块。"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化分析器。

        Args:
            config: 配置字典（可选）
        """
        self.config = config or {}
        self.orders: List[Order] = []
        self.alerts: List[StaleOrderAlert] = []
        self.summary: Dict[str, Any] = {}
        self.timelines: Dict[str, Any] = {}

    def load_data(self, file_path: str, encoding: str = "utf-8") -> int:
        """加载医嘱数据。

        Args:
            file_path: 数据文件路径
            encoding: 编码格式

        Returns:
            加载的医嘱数量

        Raises:
            AnalysisError: 加载失败
        """
        try:
            self.orders = load_orders(file_path, encoding=encoding)
            return len(self.orders)
        except Exception as e:
            raise AnalysisError(f"数据加载失败: {e}")

    def build_timelines(self) -> int:
        """构建医嘱时间线。

        Returns:
            构建的时间线数量（患者数）

        Raises:
            AnalysisError: 构建失败
        """
        try:
            self.timelines = build_patient_timeline(self.orders)
            return len(self.timelines)
        except Exception as e:
            raise AnalysisError(f"时间线构建失败: {e}")

    def detect_stale_orders(self) -> int:
        """检测老嘱未停。

        Returns:
            检测到的告警数量

        Raises:
            AnalysisError: 检测失败
        """
        try:
            self.alerts = find_stale_orders(self.timelines)
            return len(self.alerts)
        except Exception as e:
            raise AnalysisError(f"老嘱检测失败: {e}")

    def aggregate_alerts(self) -> Dict[str, Any]:
        """聚合告警统计。

        Returns:
            统计摘要字典
        """
        self.summary = get_alert_summary(self.alerts)
        return self.summary

    def generate_report(self, output_path: str, format: str = "html") -> None:
        """生成报告。

        Args:
            output_path: 输出文件路径
            format: 报告格式 (html, csv, json)

        Raises:
            AnalysisError: 生成失败
        """
        try:
            if format == "html":
                from src.report_generator import generate_html_report
                html_content = generate_html_report(self.alerts)
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(html_content)
            elif format == "csv":
                from src.exporter import export_alerts_csv
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                export_alerts_csv(self.alerts, output_path)
            elif format == "json":
                from src.exporter import export_alerts_json
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                export_alerts_json(self.alerts, output_path)
            else:
                raise AnalysisError(f"不支持的报告格式: {format}")
        except Exception as e:
            raise AnalysisError(f"报告生成失败: {e}")

    def run_full_analysis(
        self,
        input_file: str,
        output_dir: str = "output",
        formats: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """一键执行全流程。

        Args:
            input_file: 输入数据文件
            output_dir: 输出目录
            formats: 输出格式列表

        Returns:
            分析结果摘要
        """
        if formats is None:
            formats = ["csv", "html"]

        start_time = time.time()

        # 1. 加载数据
        order_count = self.load_data(input_file)

        # 2. 构建时间线
        timeline_count = self.build_timelines()

        # 3. 检测老嘱
        alert_count = self.detect_stale_orders()

        # 4. 聚合统计
        summary = self.aggregate_alerts()

        # 5. 生成报告
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for fmt in formats:
            if fmt == "html":
                self.generate_report(str(output_path / "report.html"), "html")
            elif fmt == "csv":
                self.generate_report(str(output_path / "alerts.csv"), "csv")
            elif fmt == "json":
                self.generate_report(str(output_path / "alerts.json"), "json")

        elapsed = time.time() - start_time

        return {
            "order_count": order_count,
            "timeline_count": timeline_count,
            "alert_count": alert_count,
            "summary": summary,
            "elapsed_seconds": elapsed,
        }

    def get_top_alerts(
        self,
        by: str = "dept",
        top_n: int = 10,
    ) -> List[Dict[str, Any]]:
        """获取 Top N 告警统计。

        Args:
            by: 统计维度 (dept, doctor, drug)
            top_n: 返回数量

        Returns:
            Top N 列表
        """
        if by == "dept":
            return get_top_alert_depts(self.alerts, top_n)
        elif by == "doctor":
            return get_top_alert_doctors(self.alerts, top_n)
        elif by == "drug":
            return get_top_alert_drugs(self.alerts, top_n)
        else:
            return []