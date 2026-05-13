"""命令行入口模块。

支持 analyze、report、export 三个子命令。使用 argparse。
"""
import argparse
import sys
from pathlib import Path
from typing import Optional

from src.data_loader import load_orders
from src.timeline_builder import build_patient_timeline
from src.rule_engine import find_stale_orders
from src.alert_aggregator import get_alert_summary, get_top_alert_depts, get_top_alert_doctors, get_top_alert_drugs
from src.report_generator import generate_html_report
from src.exporter import export_alerts_csv, export_alerts_json
from src.exceptions import format_error_message, DataLoadError, ValidationError, AnalysisError


__version__ = "0.1.0"


def create_parser() -> argparse.ArgumentParser:
    """创建参数解析器。

    Returns:
        配置好的 ArgumentParser
    """
    parser = argparse.ArgumentParser(
        prog="stale-order-detector",
        description="医嘱老嘱未停检测器 - 自动检测住院HIS中同一患者同一药品新嘱开始但旧嘱未停止的情况",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # analyze 子命令
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="分析医嘱数据，检测老嘱未停",
    )
    analyze_parser.add_argument(
        "input_file",
        help="医嘱数据文件（CSV 或 Excel）",
    )
    analyze_parser.add_argument(
        "--output-dir",
        "-o",
        default="output",
        help="输出目录（默认: output）",
    )
    analyze_parser.add_argument(
        "--format",
        "-f",
        choices=["csv", "json", "html"],
        default=["csv", "html"],
        nargs="+",
        help="输出格式（默认: csv html）",
    )
    analyze_parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="输出详细日志",
    )
    analyze_parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="只输出告警结果",
    )

    # report 子命令
    report_parser = subparsers.add_parser(
        "report",
        help="生成 HTML 可视化报表",
    )
    report_parser.add_argument(
        "input_file",
        help="医嘱数据文件或告警JSON文件",
    )
    report_parser.add_argument(
        "--output",
        "-o",
        default="report.html",
        help="输出文件路径（默认: report.html）",
    )
    report_parser.add_argument(
        "--format",
        "-f",
        choices=["html", "json"],
        default="html",
        help="报表格式（默认: html）",
    )
    report_parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="输出详细日志",
    )

    # export 子命令
    export_parser = subparsers.add_parser(
        "export",
        help="导出告警数据",
    )
    export_parser.add_argument(
        "input_file",
        help="医嘱数据文件或告警JSON文件",
    )
    export_parser.add_argument(
        "--output",
        "-o",
        help="输出文件路径",
    )
    export_parser.add_argument(
        "--type",
        "-t",
        choices=["alerts", "summary"],
        default="alerts",
        help="导出类型：alerts=告警列表，summary=统计摘要（默认: alerts）",
    )
    export_parser.add_argument(
        "--format",
        "-f",
        choices=["csv", "json", "excel"],
        default="csv",
        help="导出格式（默认: csv）",
    )
    export_parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="输出详细日志",
    )

    return parser


def run_analyze(args: argparse.Namespace) -> int:
    """执行 analyze 子命令。

    Args:
        args: 解析后的参数

    Returns:
        退出码（0=成功，非0=失败）
    """
    try:
        # 加载数据
        if args.verbose:
            print(f"正在加载数据: {args.input_file}")

        orders = load_orders(args.input_file)

        if args.verbose:
            print(f"已加载 {len(orders)} 条医嘱")

        # 构建时间线
        if args.verbose:
            print("正在构建医嘱时间线...")

        timelines = build_patient_timeline(orders)

        if args.verbose:
            print(f"已构建 {len(timelines)} 个患者时间线")

        # 检测老嘱未停
        if args.verbose:
            print("正在检测老嘱未停...")

        alerts = find_stale_orders(timelines)

        if args.verbose:
            print(f"检测到 {len(alerts)} 条告警")

        # 创建输出目录
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # 输出结果
        if "csv" in args.format:
            csv_path = output_dir / "alerts.csv"
            export_alerts_csv(alerts, csv_path)
            if not args.quiet:
                print(f"CSV 已导出: {csv_path}")

        if "json" in args.format:
            json_path = output_dir / "alerts.json"
            export_alerts_json(alerts, json_path)
            if not args.quiet:
                print(f"JSON 已导出: {json_path}")

        if "html" in args.format:
            html_path = output_dir / "report.html"
            html_content = generate_html_report(alerts)
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html_content)
            if not args.quiet:
                print(f"HTML 报表已生成: {html_path}")

        # 输出摘要
        if not args.quiet:
            summary = get_alert_summary(alerts)
            print("\n=== 告警摘要 ===")
            print(f"总告警数: {summary['total_alerts']}")
            print(f"涉及患者数: {summary['patient_count']}")
            print(f"涉及药品数: {summary['drug_count']}")
            print(f"涉及医生数: {summary['doctor_count']}")

        return 0

    except (DataLoadError, ValidationError, AnalysisError) as e:
        print(f"错误: {format_error_message(e)}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"未知错误: {format_error_message(e)}", file=sys.stderr)
        return 1


def run_report(args: argparse.Namespace) -> int:
    """执行 report 子命令。

    Args:
        args: 解析后的参数

    Returns:
        退出码
    """
    try:
        input_path = Path(args.input_file)

        # 如果是数据文件，先加载并分析
        if input_path.suffix.lower() in [".csv", ".xlsx", ".xls"]:
            if args.verbose:
                print(f"正在加载数据: {args.input_file}")
            orders = load_orders(args.input_file)
            timelines = build_patient_timeline(orders)
            alerts = find_stale_orders(timelines)
        elif input_path.suffix.lower() == ".json":
            # 加载已存在的告警JSON
            import json
            with open(input_path, "r", encoding="utf-8") as f:
                alerts_data = json.load(f)
            # 重建告警对象（简化处理）
            from src.models import StaleOrderAlert
            from datetime import datetime
            alerts = []
            for d in alerts_data:
                alert = StaleOrderAlert(
                    alert_id=d["alert_id"],
                    patient_id=d["patient_id"],
                    patient_name=d["patient_name"],
                    bed_no=d["bed_no"],
                    drug_name=d["drug_name"],
                    old_order_id=d["old_order_id"],
                    old_order_start_time=datetime.strptime(d["old_order_start_time"], "%Y-%m-%d %H:%M:%S"),
                    old_order_status=d["old_order_status"],
                    new_order_id=d["new_order_id"],
                    new_order_start_time=datetime.strptime(d["new_order_start_time"], "%Y-%m-%d %H:%M:%S"),
                    doctor_id=d["doctor_id"],
                    reason=d.get("reason", ""),
                )
                alerts.append(alert)
        else:
            print(f"错误: 不支持的文件格式 {input_path.suffix}", file=sys.stderr)
            return 1

        if args.format == "html":
            html_content = generate_html_report(alerts)
            output_path = Path(args.output)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html_content)
            print(f"HTML 报表已生成: {output_path}")
        else:
            print(f"错误: 不支持的格式 {args.format}", file=sys.stderr)
            return 1

        return 0

    except Exception as e:
        print(f"错误: {format_error_message(e)}", file=sys.stderr)
        return 1


def run_export(args: argparse.Namespace) -> int:
    """执行 export 子命令。

    Args:
        args: 解析后的参数

    Returns:
        退出码
    """
    try:
        input_path = Path(args.input_file)

        # 如果是数据文件，先加载并分析
        if input_path.suffix.lower() in [".csv", ".xlsx", ".xls"]:
            orders = load_orders(args.input_file)
            timelines = build_patient_timeline(orders)
            alerts = find_stale_orders(timelines)
        elif input_path.suffix.lower() == ".json":
            import json
            with open(input_path, "r", encoding="utf-8") as f:
                alerts_data = json.load(f)
            from src.models import StaleOrderAlert
            from datetime import datetime
            alerts = []
            for d in alerts_data:
                alert = StaleOrderAlert(
                    alert_id=d["alert_id"],
                    patient_id=d["patient_id"],
                    patient_name=d["patient_name"],
                    bed_no=d["bed_no"],
                    drug_name=d["drug_name"],
                    old_order_id=d["old_order_id"],
                    old_order_start_time=datetime.strptime(d["old_order_start_time"], "%Y-%m-%d %H:%M:%S"),
                    old_order_status=d["old_order_status"],
                    new_order_id=d["new_order_id"],
                    new_order_start_time=datetime.strptime(d["new_order_start_time"], "%Y-%m-%d %H:%M:%S"),
                    doctor_id=d["doctor_id"],
                    reason=d.get("reason", ""),
                )
                alerts.append(alert)
        else:
            print(f"错误: 不支持的文件格式 {input_path.suffix}", file=sys.stderr)
            return 1

        # 导出
        output_path = args.output or f"alerts.{args.format}"
        if args.format == "csv":
            export_alerts_csv(alerts, output_path)
        elif args.format == "json":
            export_alerts_json(alerts, output_path)
        else:
            print(f"错误: 不支持的导出格式 {args.format}", file=sys.stderr)
            return 1

        print(f"已导出到: {output_path}")
        return 0

    except Exception as e:
        print(f"错误: {format_error_message(e)}", file=sys.stderr)
        return 1


def main() -> int:
    """主入口函数。

    Returns:
        退出码
    """
    parser = create_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 1

    if args.command == "analyze":
        return run_analyze(args)
    elif args.command == "report":
        return run_report(args)
    elif args.command == "export":
        return run_export(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())