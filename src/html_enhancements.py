"""HTML交互增强功能模块。

为HTML报表添加搜索、高亮、图表等交互功能。
"""
from typing import Optional


def add_search_functionality(table_id: str = "alertTable") -> str:
    """添加搜索功能。

    Args:
        table_id: 表格元素ID

    Returns:
        JavaScript 代码字符串
    """
    return f"""
function searchTable() {{
    var input = document.getElementById('searchInput');
    var filter = input.value.toLowerCase();
    var table = document.getElementById('{table_id}');
    var rows = table.getElementsByTagName('tr');

    for (var i = 1; i < rows.length; i++) {{
        var row = rows[i];
        if (row.classList.contains('detail-row')) continue;

        var text = row.textContent || row.innerText;
        var nextRow = row.nextElementSibling;
        var nextRowVisible = nextRow && nextRow.classList.contains('detail-row') ? nextRow.style.display !== 'none' : false;

        if (text.toLowerCase().indexOf(filter) > -1) {{
            row.style.display = '';
            if (nextRow && nextRow.classList.contains('detail-row')) {{
                nextRow.style.display = nextRowVisible ? 'table-row' : 'none';
            }}
        }} else {{
            row.style.display = 'none';
            if (nextRow && nextRow.classList.contains('detail-row')) {{
                nextRow.style.display = 'none';
            }}
        }}
    }}
}}
"""


def add_row_highlight() -> str:
    """添加鼠标悬停高亮效果。

    Returns:
        CSS 样式字符串
    """
    return """
.row-hover:hover {
    background-color: #f5f5f5 !important;
}
.row-selected {
    background-color: #e3f2fd !important;
}
"""


def add_chart(chart_type: str = "bar") -> str:
    """使用 Chart.js 添加统计图表。

    Args:
        chart_type: 图表类型 (bar, pie, line)

    Returns:
        Chart.js 初始化代码
    """
    return f"""
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<script>
function renderCharts() {{
    const ctx = document.getElementById('statsChart');
    if (!ctx) return;

    const chart = new Chart(ctx, {{
        type: '{chart_type}',
        data: {{
            labels: ['Red', 'Blue', 'Yellow', 'Green', 'Purple', 'Orange'],
            datasets: [{{
                label: '# of Votes',
                data: [12, 19, 3, 5, 2, 3],
                backgroundColor: [
                    'rgba(255, 99, 132, 0.2)',
                    'rgba(54, 162, 235, 0.2)',
                    'rgba(255, 206, 86, 0.2)',
                    'rgba(75, 192, 192, 0.2)',
                    'rgba(153, 102, 255, 0.2)',
                    'rgba(255, 159, 64, 0.2)'
                ],
                borderColor: [
                    'rgba(255, 99, 132, 1)',
                    'rgba(54, 162, 235, 1)',
                    'rgba(255, 206, 86, 1)',
                    'rgba(75, 192, 192, 1)',
                    'rgba(153, 102, 255, 1)',
                    'rgba(255, 159, 64, 1)'
                ],
                borderWidth: 1
            }}]
        }},
        options: {{
            scales: {{
                y: {{
                    beginAtZero: true
                }}
            }}
        }}
    }});
}}

if (document.readyState === 'loading') {{
    document.addEventListener('DOMContentLoaded', renderCharts);
}} else {{
    renderCharts();
}}
</script>
"""


def add_export_button(table_id: str = "alertTable") -> str:
    """添加导出按钮。

    Args:
        table_id: 表格元素ID

    Returns:
        导出按钮 HTML 和 JavaScript 代码
    """
    return f"""
<button onclick="exportTableToCSV('{table_id}')" class="export-btn">导出CSV</button>

<script>
function exportTableToCSV(tableId) {{
    var table = document.getElementById(tableId);
    var csv = [];
    var rows = table.querySelectorAll('tr:not(.detail-row)');

    for (var i = 0; i < rows.length; i++) {{
        var row = [];
        var cols = rows[i].querySelectorAll('td, th');

        for (var j = 0; j < cols.length - 1; j++) {{
            // 跳过详情列
            if (j === cols.length - 1 && cols[j].classList.contains('detail-col')) continue;
            row.push(cols[j].textContent.replace(/,/g, ''));
        }}

        csv.push(row.join(','));
    }}

    var csvContent = csv.join('\\n');
    var link = document.createElement('a');
    link.href = 'data:text/csv;charset=utf-8,' + encodeURIComponent(csvContent);
    link.download = 'alerts_export.csv';
    link.click();
}}
</script>

<style>
.export-btn {{
    padding: 8px 16px;
    background-color: #28a745;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    margin-left: 10px;
}}
.export-btn:hover {{
    background-color: #218838;
}}
</style>
"""


def add_date_picker() -> str:
    """添加日期筛选器。

    Returns:
        日期选择器 HTML 和 JavaScript 代码
    """
    return """
<div class="date-filter">
    <label>开始日期: <input type="date" id="startDate" onchange="filterByDate()"></label>
    <label>结束日期: <input type="date" id="endDate" onchange="filterByDate()"></label>
    <button onclick="clearDateFilter()">清除筛选</button>
</div>

<script>
function filterByDate() {
    var startDate = document.getElementById('startDate').value;
    var endDate = document.getElementById('endDate').value;

    var table = document.getElementById('alertTable');
    var rows = table.getElementsByTagName('tr');

    for (var i = 1; i < rows.length; i++) {
        var row = rows[i];
        if (row.classList.contains('detail-row')) continue;

        var cells = row.getElementsByTagName('td');
        if (cells.length < 5) continue;

        // 假设第4列是日期
        var dateText = cells[4].textContent;
        var rowDate = new Date('2024-' + dateText.replace(/\//g, '-'));

        var show = true;
        if (startDate && rowDate < new Date(startDate)) show = false;
        if (endDate && rowDate > new Date(endDate)) show = false;

        row.style.display = show ? '' : 'none';
    }
}

function clearDateFilter() {
    document.getElementById('startDate').value = '';
    document.getElementById('endDate').value = '';
    filterByDate();
}
</script>

<style>
.date-filter {
    margin-bottom: 10px;
}
.date-filter label {
    margin-right: 10px;
}
.date-filter input {
    padding: 6px 10px;
    border: 1px solid #ddd;
    border-radius: 4px;
}
.date-filter button {
    padding: 6px 12px;
    background-color: #6c757d;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    margin-left: 10px;
}
</style>
"""


def inject_custom_css(css: str) -> str:
    """注入自定义 CSS。

    Args:
        css: CSS 样式字符串

    Returns:
        包裹在 style 标签中的 HTML
    """
    return f"""
<style>
{css}
</style>
"""