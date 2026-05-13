"""Mock数据生成器模块。

生成用于测试的模拟医嘱数据，包括正常场景和异常场景（老嘱未停）。
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional

from src.models import Order


# 模拟数据池
PATIENT_NAMES = [
    "张三", "李四", "王五", "赵六", "孙七", "周八", "吴九", "郑十",
    "陈一", "林二", "黄三", "杨四", "朱五", "胡六", "郭七", "何八",
]

BED_PREFIXES = ["A", "B", "C", "D", "E"]
BED_NUMS = ["001", "002", "003", "004", "005", "006", "007", "008", "009", "010"]

DRUGS = [
    ("D001", "阿司匹林肠溶片", "100mg"),
    ("D002", "复方甘草口服溶液", "10ml"),
    ("D003", "盐酸二甲双胍片", "500mg"),
    ("D004", "氯雷他定片", "10mg"),
    ("D005", "布洛芬缓释胶囊", "300mg"),
    ("D006", "头孢克肟分散片", "100mg"),
    ("D007", "蒙脱石散", "3g"),
    ("D008", "维生素C片", "100mg"),
]

DEPTS = ["D01", "D02", "D03", "D04", "D05"]
DOCTORS = ["DOC001", "DOC002", "DOC003", "DOC004", "DOC005"]


def generate_patients(count: int = 50) -> List[dict]:
    """生成模拟患者数据。

    Args:
        count: 患者数量

    Returns:
        患者字典列表
    """
    patients = []
    for i in range(count):
        patient = {
            "patient_id": f"P{i+1:03d}",
            "patient_name": random.choice(PATIENT_NAMES),
            "bed_no": f"{random.choice(BED_PREFIXES)}{random.choice(BED_NUMS)}",
            "dept_id": random.choice(DEPTS),
        }
        patients.append(patient)
    return patients


def generate_drugs() -> List[dict]:
    """生成模拟药品数据。

    Returns:
        药品字典列表
    """
    return [
        {
            "drug_code": code,
            "drug_name": name,
            "spec": spec,
        }
        for code, name, spec in DRUGS
    ]


def generate_depts() -> List[dict]:
    """生成模拟科室数据。

    Returns:
        科室字典列表
    """
    return [{"dept_id": dept, "dept_name": f"科室{dept}"} for dept in DEPTS]


def generate_mock_orders(
    patient_count: int = 10,
    orders_per_patient: int = 5,
    include_stale: bool = True,
    start_date: Optional[datetime] = None,
) -> List[Order]:
    """生成模拟医嘱数据。

    Args:
        patient_count: 患者数量
        orders_per_patient: 每个患者的医嘱数量
        include_stale: 是否包含老嘱未停场景
        start_date: 开始日期（默认今天）

    Returns:
        Order 对象列表
    """
    if start_date is None:
        start_date = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)

    patients = generate_patients(patient_count)
    drugs = generate_drugs()
    orders = []
    order_id = 1

    for patient in patients:
        # 随机选择药品数量
        used_drugs = random.sample(drugs, min(random.randint(1, 3), len(drugs)))

        for drug in used_drugs:
            # 生成该药品的医嘱序列
            base_time = start_date + timedelta(hours=random.randint(0, 6))

            for i in range(random.randint(1, orders_per_patient)):
                order_time = base_time + timedelta(hours=i * random.randint(2, 6))

                # 决定是否结束
                if i < orders_per_patient - 1 and random.random() > 0.3:
                    end_time = order_time + timedelta(hours=random.randint(4, 8))
                    status = 2  # 已完成
                else:
                    end_time = None
                    status = 1 if i > 0 else 0  # 执行中或新开

                order = Order(
                    order_id=f"O{order_id:04d}",
                    patient_id=patient["patient_id"],
                    patient_name=patient["patient_name"],
                    bed_no=patient["bed_no"],
                    drug_code=drug["drug_code"],
                    drug_name=drug["drug_name"],
                    dept_id=patient["dept_id"],
                    doctor_id=random.choice(DOCTORS),
                    start_time=order_time,
                    end_time=end_time,
                    status=status,
                )
                orders.append(order)
                order_id += 1

    return orders


def generate_stale_order_scenario(
    patient_id: str = "P001",
    patient_name: str = "测试患者",
    bed_no: str = "A001",
    drug_code: str = "D001",
    drug_name: str = "阿司匹林",
) -> List[Order]:
    """生成包含老嘱未停的测试场景。

    Args:
        patient_id: 患者ID
        patient_name: 患者姓名
        bed_no: 床号
        drug_code: 药品编码
        drug_name: 药品名称

    Returns:
        包含老嘱未停场景的 Order 列表
    """
    start_time = datetime(2024, 1, 15, 8, 0)

    orders = [
        # 第一条医嘱，未停止（老嘱）
        Order(
            order_id="STALE001",
            patient_id=patient_id,
            patient_name=patient_name,
            bed_no=bed_no,
            drug_code=drug_code,
            drug_name=drug_name,
            dept_id="D01",
            doctor_id="DOC001",
            start_time=start_time,
            end_time=None,
            status=1,  # 执行中
        ),
        # 第二条医嘱（新嘱），在旧嘱未停止时开立
        Order(
            order_id="STALE002",
            patient_id=patient_id,
            patient_name=patient_name,
            bed_no=bed_no,
            drug_code=drug_code,
            drug_name=drug_name,
            dept_id="D01",
            doctor_id="DOC001",
            start_time=start_time + timedelta(hours=4),
            end_time=None,
            status=0,  # 新开
        ),
    ]
    return orders


def save_to_csv(orders: List[Order], output_path: str) -> None:
    """保存模拟数据到 CSV 文件。

    Args:
        orders: 医嘱列表
        output_path: 输出文件路径
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        fieldnames = [
            "order_id", "patient_id", "patient_name", "bed_no",
            "drug_code", "drug_name", "dept_id", "doctor_id",
            "start_time", "end_time", "status", "parent_order_id",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for order in orders:
            row = order.to_dict()
            writer.writerow(row)


def save_to_excel(orders: List[Order], output_path: str) -> None:
    """保存模拟数据到 Excel 文件。

    Args:
        orders: 医嘱列表
        output_path: 输出文件路径
    """
    try:
        import openpyxl
    except ImportError:
        raise ImportError("需要安装 openpyxl: pip install openpyxl")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "医嘱数据"

    fieldnames = [
        "order_id", "patient_id", "patient_name", "bed_no",
        "drug_code", "drug_name", "dept_id", "doctor_id",
        "start_time", "end_time", "status", "parent_order_id",
    ]

    # 写入表头
    for col, field in enumerate(fieldnames, 1):
        ws.cell(row=1, column=col, value=field)

    # 写入数据
    for row_idx, order in enumerate(orders, 2):
        for col_idx, field in enumerate(fieldnames, 1):
            value = getattr(order, field, "")
            if hasattr(value, "strftime"):
                value = value.strftime("%Y-%m-%d %H:%M:%S")
            ws.cell(row=row_idx, column=col_idx, value=value)

    wb.save(output_path)