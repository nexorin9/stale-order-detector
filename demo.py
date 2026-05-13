"""演示脚本 - 展示完整分析流程。"""
import sys
from pathlib import Path

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from datetime import datetime, timedelta
from src.mock_data_generator import generate_mock_orders, save_to_csv
from src.data_loader import load_orders
from src.timeline_builder import build_patient_timeline
from src.rule_engine import find_stale_orders
from src.alert_aggregator import get_alert_summary, get_top_alert_depts
from src.report_generator import generate_html_report
from src.exporter import export_alerts_csv


def generate_demo_data():
    """生成演示数据。"""
    print("正在生成演示数据...")

    # 创建测试数据目录
    demo_dir = Path(__file__).parent / "demo_data"
    demo_dir.mkdir(exist_ok=True)

    # 生成包含老嘱未停场景的数据
    orders = generate_mock_orders(
        patient_count=5,
        orders_per_patient=4,
        include_stale=True,
        start_date=datetime(2024, 1, 15, 8, 0),
    )

    # 添加一个确定的老嘱未停场景
    from src.models import Order
    stale_scenario = [
        Order(
            order_id="DEMO001",
            patient_id="P999",
            patient_name="演示患者",
            bed_no="Z001",
            drug_code="D001",
            drug_name="阿司匹林肠溶片",
            dept_id="D01",
            doctor_id="DOC999",
            start_time=datetime(2024, 1, 15, 8, 0),
            end_time=None,
            status=1,
        ),
        Order(
            order_id="DEMO002",
            patient_id="P999",
            patient_name="演示患者",
            bed_no="Z001",
            drug_code="D001",
            drug_name="阿司匹林肠溶片",
            dept_id="D01",
            doctor_id="DOC999",
            start_time=datetime(2024, 1, 15, 14, 0),
            end_time=None,
            status=0,
        ),
    ]
    orders.extend(stale_scenario)

    # 保存到 CSV
    csv_path = demo_dir / "demo_orders.csv"
    save_to_csv(orders, str(csv_path))

    print(f"演示数据已生成: {csv_path}")
    print(f"总医嘱数: {len(orders)}")

    return str(csv_path)


def run_demo():
    """执行完整演示流程。"""
    print("=" * 50)
    print("医嘱老嘱未停检测器 - 演示")
    print("=" * 50)
    print()

    # 1. 生成演示数据
    csv_path = generate_demo_data()
    print()

    # 2. 加载数据
    print("正在加载医嘱数据...")
    orders = load_orders(csv_path)
    print(f"已加载 {len(orders)} 条医嘱")
    print()

    # 3. 构建时间线
    print("正在构建医嘱时间线...")
    timelines = build_patient_timeline(orders)
    print(f"已构建 {len(timelines)} 个患者时间线")
    print()

    # 4. 检测老嘱未停
    print("正在检测老嘱未停情况...")
    alerts = find_stale_orders(timelines)
    print(f"检测到 {len(alerts)} 条告警")
    print()

    # 5. 统计摘要
    summary = get_alert_summary(alerts)
    print("=== 告警统计摘要 ===")
    print(f"  总告警数: {summary['total_alerts']}")
    print(f"  涉及患者: {summary['patient_count']}")
    print(f"  涉及药品: {summary['drug_count']}")
    print(f"  涉及医生: {summary['doctor_count']}")
    print()

    # 6. Top 科室
    if alerts:
        top_depts = get_top_alert_depts(alerts, top_n=3)
        if top_depts:
            print("告警最多的科室:")
            for dept in top_depts[:3]:
                print(f"  {dept['dept_id']}: {dept['alert_count']} 条告警")
        print()

    # 7. 生成 HTML 报表
    print("正在生成 HTML 报表...")
    html_content = generate_html_report(alerts, title="医嘱老嘱未停告警报表 - 演示")
    report_path = Path(__file__).parent / "demo_report.html"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"HTML 报表已生成: {report_path}")
    print()

    # 8. 导出 CSV
    print("正在导出告警到 CSV...")
    csv_export_path = Path(__file__).parent / "demo_alerts.csv"
    export_alerts_csv(alerts, str(csv_export_path))
    print(f"CSV 已导出: {csv_export_path}")
    print()

    # 9. 打印告警详情
    if alerts:
        print("=== 告警详情 ===")
        for i, alert in enumerate(alerts[:5], 1):
            print(f"{i}. {alert.patient_name}({alert.bed_no}) - {alert.drug_name}")
            print(f"   旧嘱: {alert.old_order_id} ({alert.old_order_start_time.strftime('%m-%d %H:%M')})")
            print(f"   新嘱: {alert.new_order_id} ({alert.new_order_start_time.strftime('%m-%d %H:%M')})")
            print(f"   原因: {alert.reason}")
            print()
        if len(alerts) > 5:
            print(f"... 还有 {len(alerts) - 5} 条告警")
    else:
        print("没有检测到告警")

    print()
    print("=" * 50)
    print("演示完成!")
    print("=" * 50)


def print_summary():
    """打印演示摘要。"""
    print("""
使用说明:
1. 查看 demo_alerts.csv 了解告警数据
2. 用浏览器打开 demo_report.html 查看可视化报表
3. 修改 demo_data/demo_orders.csv 中的数据重新分析
""")


if __name__ == "__main__":
    run_demo()
    print_summary()