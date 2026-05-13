"""数据模型模块。

定义医嘱、医嘱时间线和告警记录的数据结构。
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any


@dataclass
class Order:
    """医嘱数据模型。

    Attributes:
        order_id: 医嘱唯一标识
        patient_id: 患者ID
        patient_name: 患者姓名
        bed_no: 床号
        drug_code: 药品编码
        drug_name: 药品名称
        dept_id: 科室ID
        doctor_id: 医生ID
        start_time: 开始时间
        end_time: 结束时间（为空表示未停止）
        status: 医嘱状态（0=新开, 1=执行中, 2=已完成, 3=已取消）
        parent_order_id: 父医嘱ID（用于成组医嘱）
    """
    order_id: str
    patient_id: str
    patient_name: str
    bed_no: str
    drug_code: str
    drug_name: str
    dept_id: str
    doctor_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: int = 0
    parent_order_id: Optional[str] = None

    def __repr__(self) -> str:
        end = self.end_time.strftime("%Y-%m-%d %H:%M") if self.end_time else "未停止"
        return (f"Order(id={self.order_id}, patient={self.patient_name}, "
                f"drug={self.drug_name}, status={self.status}, end={end})")

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式，便于序列化和导出。"""
        return {
            "order_id": self.order_id,
            "patient_id": self.patient_id,
            "patient_name": self.patient_name,
            "bed_no": self.bed_no,
            "drug_code": self.drug_code,
            "drug_name": self.drug_name,
            "dept_id": self.dept_id,
            "doctor_id": self.doctor_id,
            "start_time": self.start_time.strftime("%Y-%m-%d %H:%M:%S") if self.start_time else None,
            "end_time": self.end_time.strftime("%Y-%m-%d %H:%M:%S") if self.end_time else None,
            "status": self.status,
            "parent_order_id": self.parent_order_id,
        }


@dataclass
class TimelineGroup:
    """单个药品的医嘱时间线组。

    Attributes:
        patient_id: 患者ID
        drug_code: 药品编码
        drug_name: 药品名称
        orders: 按时间排序的医嘱列表
    """
    patient_id: str
    drug_code: str
    drug_name: str
    orders: List[Order] = field(default_factory=list)

    def add_order(self, order: Order) -> None:
        """添加医嘱并保持时间排序。"""
        self.orders.append(order)
        self.orders.sort(key=lambda o: o.start_time)

    def get_active_count(self) -> int:
        """获取活跃医嘱数量。"""
        return sum(1 for o in self.orders if self._is_active(o))

    def _is_active(self, order: Order) -> bool:
        """判断医嘱是否处于活跃状态。"""
        return order.end_time is None and order.status not in (2, 3)

    def get_summary(self) -> Dict[str, Any]:
        """返回时间线摘要信息。"""
        if not self.orders:
            return {
                "patient_id": self.patient_id,
                "drug_code": self.drug_code,
                "drug_name": self.drug_name,
                "order_count": 0,
                "time_range": None,
                "active_count": 0,
            }

        start_times = [o.start_time for o in self.orders]
        return {
            "patient_id": self.patient_id,
            "drug_code": self.drug_code,
            "drug_name": self.drug_name,
            "order_count": len(self.orders),
            "time_range": (
                min(start_times).strftime("%Y-%m-%d %H:%M"),
                max(start_times).strftime("%Y-%m-%d %H:%M")
            ),
            "active_count": self.get_active_count(),
        }


@dataclass
class PatientOrderTimeline:
    """患者所有医嘱时间线。

    Attributes:
        patient_id: 患者ID
        patient_name: 患者姓名
        bed_no: 床号
        dept_id: 科室ID
        drug_timelines: 按药品分组的时间线字典 {drug_code: TimelineGroup}
    """
    patient_id: str
    patient_name: str
    bed_no: str
    dept_id: str
    drug_timelines: Dict[str, TimelineGroup] = field(default_factory=dict)

    def add_order(self, order: Order) -> None:
        """添加医嘱到对应药品的时间线。"""
        if order.drug_code not in self.drug_timelines:
            self.drug_timelines[order.drug_code] = TimelineGroup(
                patient_id=self.patient_id,
                drug_code=order.drug_code,
                drug_name=order.drug_name,
            )
        self.drug_timelines[order.drug_code].add_order(order)

    def get_drug_codes(self) -> List[str]:
        """获取该患者使用过的所有药品编码。"""
        return list(self.drug_timelines.keys())

    def get_summary(self) -> Dict[str, Any]:
        """返回患者时间线摘要。"""
        return {
            "patient_id": self.patient_id,
            "patient_name": self.patient_name,
            "bed_no": self.bed_no,
            "dept_id": self.dept_id,
            "drug_count": len(self.drug_timelines),
            "total_orders": sum(len(t.orders) for t in self.drug_timelines.values()),
        }


@dataclass
class StaleOrderAlert:
    """老嘱未停告警记录。

    Attributes:
        alert_id: 告警唯一标识
        patient_id: 患者ID
        patient_name: 患者姓名
        bed_no: 床号
        drug_name: 药品名称
        old_order_id: 旧医嘱ID
        old_order_start_time: 旧医嘱开始时间
        old_order_status: 旧医嘱状态
        new_order_id: 新医嘱ID
        new_order_start_time: 新医嘱开始时间
        doctor_id: 责任医生ID
        nurse_id: 责任护士ID
        alert_time: 告警生成时间
        reason: 告警原因描述
    """
    alert_id: str
    patient_id: str
    patient_name: str
    bed_no: str
    drug_name: str
    old_order_id: str
    old_order_start_time: datetime
    old_order_status: int
    new_order_id: str
    new_order_start_time: datetime
    doctor_id: str
    nurse_id: Optional[str] = None
    alert_time: datetime = field(default_factory=datetime.now)
    reason: str = ""

    def __repr__(self) -> str:
        return (f"StaleOrderAlert(patient={self.patient_name}, bed={self.bed_no}, "
                f"drug={self.drug_name}, old_order={self.old_order_id}, "
                f"new_order={self.new_order_id})")

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式，便于序列化和导出。"""
        return {
            "alert_id": self.alert_id,
            "patient_id": self.patient_id,
            "patient_name": self.patient_name,
            "bed_no": self.bed_no,
            "drug_name": self.drug_name,
            "old_order_id": self.old_order_id,
            "old_order_start_time": self.old_order_start_time.strftime("%Y-%m-%d %H:%M:%S"),
            "old_order_status": self.old_order_status,
            "new_order_id": self.new_order_id,
            "new_order_start_time": self.new_order_start_time.strftime("%Y-%m-%d %H:%M:%S"),
            "doctor_id": self.doctor_id,
            "nurse_id": self.nurse_id,
            "alert_time": self.alert_time.strftime("%Y-%m-%d %H:%M:%S"),
            "reason": self.reason,
        }