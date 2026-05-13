# 文件格式说明

## 输入文件格式

### CSV 格式

CSV 文件应使用 UTF-8 或 GBK 编码，包含以下列：

```csv
order_id,patient_id,patient_name,bed_no,drug_code,drug_name,dept_id,doctor_id,start_time,end_time,status,parent_order_id
O001,P001,张三,A001,D001,阿司匹林肠溶片,D01,DOC001,2024-01-15 08:00:00,2024-01-15 18:00:00,2,
O002,P001,张三,A001,D002,复方甘草口服溶液,D01,DOC001,2024-01-15 14:00:00,,1,
```

#### 字段说明

| 字段名 | 数据类型 | 必填 | 说明 |
|--------|----------|------|------|
| order_id | 字符串 | 是 | 医嘱唯一标识符 |
| patient_id | 字符串 | 是 | 患者唯一标识符 |
| patient_name | 字符串 | 是 | 患者姓名 |
| bed_no | 字符串 | 是 | 床号 |
| drug_code | 字符串 | 是 | 药品编码 |
| drug_name | 字符串 | 是 | 药品名称 |
| dept_id | 字符串 | 是 | 科室编码 |
| doctor_id | 字符串 | 是 | 医生工号 |
| start_time | 日期时间 | 是 | 医嘱开始时间 |
| end_time | 日期时间 | 否 | 医嘱结束时间（为空表示未停止） |
| status | 整数 | 否 | 医嘱状态（0=新开, 1=执行中, 2=已完成, 3=已取消） |
| parent_order_id | 字符串 | 否 | 父医嘱ID（用于成组医嘱） |

### Excel 格式

支持 .xlsx 和 .xls 格式，工作表第一行必须为表头，数据从第二行开始。

字段要求与 CSV 相同。

### 日期格式支持

导入时支持以下日期格式：

- `YYYY-MM-DD HH:MM:SS`
- `YYYY-MM-DD HH:MM`
- `YYYY-MM-DD`
- `YYYY/MM/DD HH:MM:SS`
- `YYYY/MM/DD HH:MM`
- `YYYY/MM/DD`
- `MM/DD/YYYY HH:MM:SS`
- `MM/DD/YYYY`

## 输出文件格式

### CSV 导出

导出的 CSV 文件使用 UTF-8-BOM 编码（便于 Excel 打开），包含以下列：

```csv
alert_id,patient_id,patient_name,bed_no,drug_name,old_order_id,old_order_start_time,old_order_status,new_order_id,new_order_start_time,doctor_id,alert_time,reason
ALERT-O001-O002,P001,张三,A001,阿司匹林,O001,2024-01-15 08:00:00,1,O002,2024-01-15 14:00:00,DOC001,2024-01-15 14:05:00,旧嘱（O001...）未停止
```

### JSON 导出

导出的 JSON 文件使用 UTF-8 编码，格式如下：

```json
[
  {
    "alert_id": "ALERT-O001-O002",
    "patient_id": "P001",
    "patient_name": "张三",
    "bed_no": "A001",
    "drug_name": "阿司匹林",
    "old_order_id": "O001",
    "old_order_start_time": "2024-01-15 08:00:00",
    "old_order_status": 1,
    "new_order_id": "O002",
    "new_order_start_time": "2024-01-15 14:00:00",
    "doctor_id": "DOC001",
    "alert_time": "2024-01-15 14:05:00",
    "reason": "旧嘱（O001...）未停止"
  }
]
```

### HTML 报表

生成的 HTML 报表为自包含文件，无需外部依赖（CSS 内联），包含：

- 统计卡片区域
- 搜索过滤区域
- 告警列表表格（可展开详情）
- 内联 JavaScript 实现交互功能

## 配置文件格式

### config.yaml

```yaml
# 时间相关配置
time_window_days: 7

# 告警阈值
alert_threshold: 1

# 输出格式
output_format:
  - csv
  - html

# 日志配置
log_level: INFO

# 日期格式
date_format: "%Y-%m-%d %H:%M:%S"

# 文件编码
encoding: utf-8

# HTML 报表配置
html:
  title: "医嘱老嘱未停告警报表"
  theme: "light"

# CSV 配置
csv:
  encoding: "utf-8-sig"
  include_header: true

# 规则配置
rule:
  check_time_overlap: true
  check_status: true
  auto_fix: false
```