"""HTML可视化报表生成器模块。

生成可交互的 HTML 告警报表，支持按科室/医生/药品筛选，显示告警详情。
"""
from typing import List

from src.models import StaleOrderAlert


def generate_html_report(
    alerts: List[StaleOrderAlert],
    title: str = "医嘱老嘱未停告警报表",
) -> str:
    """生成 HTML 报表。

    Args:
        alerts: 告警列表
        title: 报表标题

    Returns:
        HTML 字符串
    """
    # 计算统计数据
    total_alerts = len(alerts)
    patient_ids = set(a.patient_id for a in alerts)
    dept_ids = set(a.doctor_id[:3] if a.doctor_id else "UNK" for a in alerts)
    patient_count = len(patient_ids)
    dept_count = len(dept_ids)

    # 生成告警行
    alert_rows = ""
    for alert in alerts:
        alert_rows += f"""
        <tr onclick="toggleDetail(this)">
            <td>{alert.patient_name}</td>
            <td>{alert.bed_no}</td>
            <td>{alert.drug_name}</td>
            <td>{alert.old_order_id}</td>
            <td>{alert.old_order_start_time.strftime('%m-%d %H:%M')}</td>
            <td>{alert.new_order_id}</td>
            <td>{alert.new_order_start_time.strftime('%m-%d %H:%M')}</td>
            <td>{alert.doctor_id}</td>
            <td><span class="reason">{alert.reason[:30]}...</span></td>
        </tr>
        <tr class="detail-row" style="display:none">
            <td colspan="9">
                <strong>告警详情：</strong><br>
                患者：{alert.patient_name}（{alert.patient_id}）<br>
                床号：{alert.bed_no}<br>
                药品：{alert.drug_name}<br>
                旧嘱ID：{alert.old_order_id}，开始时间：{alert.old_order_start_time.strftime('%Y-%m-%d %H:%M:%S')}，状态：{alert.old_order_status}<br>
                新嘱ID：{alert.new_order_id}，开始时间：{alert.new_order_start_time.strftime('%Y-%m-%d %H:%M:%S')}<br>
                责任医生：{alert.doctor_id}<br>
                告警时间：{alert.alert_time.strftime('%Y-%m-%d %H:%M:%S')}<br>
                原因：{alert.reason}
            </td>
        </tr>
        """

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        h1 {{
            color: #333;
            margin-bottom: 20px;
        }}
        .stats {{
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            min-width: 150px;
        }}
        .stat-card .label {{
            color: #666;
            font-size: 14px;
        }}
        .stat-card .value {{
            color: #333;
            font-size: 28px;
            font-weight: bold;
        }}
        .filter-section {{
            background: white;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .filter-section input {{
            padding: 8px 12px;
            border: 1px solid #ddd;
            border-radius: 4px;
            width: 300px;
        }}
        .filter-section button {{
            padding: 8px 16px;
            background-color: #007bff;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }}
        .table-container {{
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            overflow: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th {{
            background-color: #f8f9fa;
            color: #333;
            font-weight: 600;
            text-align: left;
            padding: 12px;
            border-bottom: 2px solid #dee2e6;
            position: sticky;
            top: 0;
        }}
        td {{
            padding: 12px;
            border-bottom: 1px solid #dee2e6;
        }}
        tr:hover {{
            background-color: #f8f9fa;
            cursor: pointer;
        }}
        .detail-row {{
            background-color: #f8f9fa !important;
        }}
        .detail-row td {{
            padding: 15px;
            line-height: 1.6;
        }}
        .reason {{
            color: #666;
        }}
        .no-data {{
            text-align: center;
            padding: 40px;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{title}</h1>

        <div class="stats">
            <div class="stat-card">
                <div class="label">总告警数</div>
                <div class="value">{total_alerts}</div>
            </div>
            <div class="stat-card">
                <div class="label">涉及患者</div>
                <div class="value">{patient_count}</div>
            </div>
            <div class="stat-card">
                <div class="label">涉及科室</div>
                <div class="value">{dept_count}</div>
            </div>
        </div>

        <div class="filter-section">
            <input type="text" id="searchInput" placeholder="搜索患者姓名、床号、药品..." onkeyup="filterTable()">
        </div>

        <div class="table-container">
            <table id="alertTable">
                <thead>
                    <tr>
                        <th>患者姓名</th>
                        <th>床号</th>
                        <th>药品名称</th>
                        <th>旧医嘱ID</th>
                        <th>旧嘱开始时间</th>
                        <th>新医嘱ID</th>
                        <th>新嘱开始时间</th>
                        <th>责任医生</th>
                        <th>告警原因</th>
                    </tr>
                </thead>
                <tbody>
                    {alert_rows if alert_rows else '<tr><td colspan="9" class="no-data">没有找到告警记录</td></tr>'}
                </tbody>
            </table>
        </div>
    </div>

    <script>
        function toggleDetail(row) {{
            var nextRow = row.nextElementSibling;
            if (nextRow && nextRow.classList.contains('detail-row')) {{
                if (nextRow.style.display === 'none') {{
                    nextRow.style.display = 'table-row';
                }} else {{
                    nextRow.style.display = 'none';
                }}
            }}
        }}

        function filterTable() {{
            var input = document.getElementById('searchInput');
            var filter = input.value.toLowerCase();
            var table = document.getElementById('alertTable');
            var rows = table.getElementsByTagName('tr');

            for (var i = 1; i < rows.length; i++) {{
                var row = rows[i];
                if (row.classList.contains('detail-row')) continue;

                var text = row.textContent || row.innerText;
                row.style.display = text.toLowerCase().indexOf(filter) > -1 ? '' : 'none';
                var nextRow = row.nextElementSibling;
                if (nextRow && nextRow.classList.contains('detail-row')) {{
                    nextRow.style.display = row.style.display;
                }}
            }}
        }}

        function exportCSV() {{
            var table = document.getElementById('alertTable');
            var csv = [];
            var rows = table.querySelectorAll('tr:not(.detail-row)');

            for (var i = 0; i < rows.length; i++) {{
                var row = [], cols = rows[i].querySelectorAll('td, th');
                for (var j = 0; j < cols.length - 1; j++) {{
                    row.push(cols[j].textContent);
                }}
                csv.push(row.join(','));
            }}

            var csvContent = csv.join('\\n');
            var link = document.createElement('a');
            link.href = 'data:text/csv;charset=utf-8,' + encodeURIComponent(csvContent);
            link.download = 'alerts.csv';
            link.click();
        }}
    </script>
</body>
</html>
"""
    return html