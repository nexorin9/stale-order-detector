"""数据加载器模块。

支持从 CSV 和 Excel 文件导入 HIS 医嘱数据，处理编码、缺失值、日期解析。
"""
import csv
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Union, Dict, Any

from src.models import Order
from src.exceptions import DataLoadError, ValidationError


# 支持的日期格式列表
DATE_FORMATS = [
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d",
    "%Y/%m/%d %H:%M:%S",
    "%Y/%m/%d %H:%M",
    "%Y/%m/%d",
    "%m/%d/%Y %H:%M:%S",
    "%m/%d/%Y",
]

# 必填字段
REQUIRED_FIELDS = [
    "order_id",
    "patient_id",
    "patient_name",
    "bed_no",
    "drug_code",
    "drug_name",
    "dept_id",
    "doctor_id",
    "start_time",
]


def parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """解析日期字符串为 datetime 对象。

    Args:
        date_str: 日期字符串

    Returns:
        datetime 对象，解析失败返回 None
    """
    if not date_str or str(date_str).strip() == "":
        return None

    date_str = str(date_str).strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None


class DataValidator:
    """数据验证器。"""

    @staticmethod
    def validate_required_fields(data: List[Dict[str, Any]]) -> List[str]:
        """验证必填字段是否完整。

        Args:
            data: 字典列表

        Returns:
            错误信息列表
        """
        errors = []
        for i, row in enumerate(data, 1):
            for field in REQUIRED_FIELDS:
                if field not in row or str(row.get(field, "")).strip() == "":
                    errors.append(f"第 {i} 行缺少必填字段: {field}")
        return errors

    @staticmethod
    def validate_date_format(data: List[Dict[str, Any]]) -> List[str]:
        """验证日期格式。

        Args:
            data: 字典列表

        Returns:
            错误信息列表
        """
        errors = []
        date_fields = ["start_time", "end_time"]
        for i, row in enumerate(data, 1):
            for field in date_fields:
                if field in row and str(row.get(field, "")).strip() != "":
                    if parse_date(str(row[field])) is None:
                        errors.append(f"第 {i} 行字段 {field} 日期格式无效: {row[field]}")
        return errors

    @staticmethod
    def validate_status(data: List[Dict[str, Any]]) -> List[str]:
        """验证医嘱状态。

        Args:
            data: 字典列表

        Returns:
            错误信息列表
        """
        errors = []
        for i, row in enumerate(data, 1):
            status = row.get("status")
            if status is not None and status != "":
                try:
                    s = int(status)
                    if s < 0 or s > 3:
                        errors.append(f"第 {i} 行 status 超出范围 (0-3): {status}")
                except (ValueError, TypeError):
                    errors.append(f"第 {i} 行 status 不是有效整数: {status}")
        return errors

    def validate(self, data: List[Dict[str, Any]]) -> None:
        """验证数据，失败则抛出异常。

        Args:
            data: 字典列表

        Raises:
            ValidationError: 验证失败
        """
        errors = []
        errors.extend(self.validate_required_fields(data))
        errors.extend(self.validate_date_format(data))
        errors.extend(self.validate_status(data))

        if errors:
            raise ValidationError(f"数据验证失败:\n" + "\n".join(errors[:10]))


class CSVLoader:
    """CSV 文件加载器。"""

    def __init__(self, encoding: str = "utf-8"):
        """初始化加载器。

        Args:
            encoding: 文件编码，默认 utf-8
        """
        self.encoding = encoding

    def load(self, file_path: Union[str, Path]) -> List[Dict[str, Any]]:
        """加载 CSV 文件。

        Args:
            file_path: 文件路径

        Returns:
            字典列表

        Raises:
            DataLoadError: 加载失败
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise DataLoadError(f"文件不存在: {file_path}")

        # 尝试不同编码
        for enc in [self.encoding, "gbk", "gb2312", "gb18030"]:
            try:
                with open(file_path, "r", encoding=enc) as f:
                    reader = csv.DictReader(f)
                    data = list(reader)
                    # 移除 BOM 字符（如果存在），并规范化所有行
                    if data:
                        new_data = []
                        for row in data:
                            new_row = {k.lstrip('\ufeff'): v for k, v in row.items()}
                            new_data.append(new_row)
                        data = new_data
                    return data
            except UnicodeDecodeError:
                continue

        raise DataLoadError(f"无法解码文件，请检查编码: {file_path}")


class ExcelLoader:
    """Excel 文件加载器。"""

    @staticmethod
    def load(file_path: Union[str, Path]) -> List[Dict[str, Any]]:
        """加载 Excel 文件。

        Args:
            file_path: 文件路径

        Returns:
            字典列表

        Raises:
            DataLoadError: 加载失败
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise DataLoadError(f"文件不存在: {file_path}")

        try:
            import openpyxl
        except ImportError:
            raise DataLoadError("需要安装 openpyxl 库: pip install openpyxl")

        try:
            wb = openpyxl.load_workbook(file_path, data_only=True)
            ws = wb.active

            # 获取表头
            headers = [cell.value for cell in ws[1]]
            if not headers or None in headers:
                raise DataLoadError(f"Excel 文件表头无效: {headers}")

            # 读取数据行
            data = []
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                if all(v is None for v in row):
                    continue  # 跳过空行
                row_dict = {}
                for header, value in zip(headers, row):
                    # 处理 Excel 日期
                    if hasattr(value, "strftime"):
                        value = value.strftime("%Y-%m-%d %H:%M:%S")
                    row_dict[header] = value
                data.append(row_dict)

            return data
        except Exception as e:
            raise DataLoadError(f"加载 Excel 文件失败: {e}")


def load_orders(
    file_path: Union[str, Path],
    encoding: str = "utf-8",
    validate: bool = True,
) -> List[Order]:
    """加载医嘱数据。

    Args:
        file_path: 文件路径（CSV 或 Excel）
        encoding: CSV 文件编码
        validate: 是否验证数据

    Returns:
        Order 对象列表

    Raises:
        DataLoadError: 加载失败
        ValidationError: 验证失败
    """
    file_path = Path(file_path)
    suffix = file_path.suffix.lower()

    # 根据扩展名选择加载器
    if suffix in [".csv"]:
        raw_data = CSVLoader(encoding=encoding).load(file_path)
    elif suffix in [".xlsx", ".xls"]:
        raw_data = ExcelLoader.load(file_path)
    else:
        raise DataLoadError(f"不支持的文件格式: {suffix}，仅支持 CSV 和 Excel")

    # 验证数据
    if validate:
        validator = DataValidator()
        validator.validate(raw_data)

    # 转换为 Order 对象
    orders = []
    for row in raw_data:
        try:
            order = Order(
                order_id=str(row["order_id"]),
                patient_id=str(row["patient_id"]),
                patient_name=str(row["patient_name"]),
                bed_no=str(row["bed_no"]),
                drug_code=str(row["drug_code"]),
                drug_name=str(row["drug_name"]),
                dept_id=str(row["dept_id"]),
                doctor_id=str(row["doctor_id"]),
                start_time=parse_date(row["start_time"]),
                end_time=parse_date(row.get("end_time")),
                status=int(row["status"]) if row.get("status") not in (None, "") else 0,
                parent_order_id=row.get("parent_order_id"),
            )
            orders.append(order)
        except Exception as e:
            raise DataLoadError(f"第 {len(orders) + 1} 行数据转换失败: {e}")

    return orders