from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

@dataclass
class TemperatureLog:
    refrigerator_id: str
    timestamp: datetime
    temperature: float  # 摄氏度
    is_exceeded: bool = False  # 是否超过阈值

@dataclass
class BloodBag:
    bag_id: str
    blood_type: str  # e.g., "A+", "O-"
    collection_date: datetime
    refrigerator_id: str
    status: str  # stored / dispensed / transfused / returned

@dataclass
class BloodDispense:
    bag_id: str
    dispense_time: datetime
    nurse_id: str
    patient_id: str
    surgery_room: Optional[str] = None

@dataclass
class Refrigerator:
    refrigerator_id: str
    location: str  # e.g., "输血科1号冰箱"
    temp_min: float = 2.0
    temp_max: float = 8.0
    temperature_logs: List[TemperatureLog] = field(default_factory=list)
    is_abnormal: bool = False  # 冰箱是否有温控异常

@dataclass
class TraceResult:
    bag_id: str
    patient_id: str
    surgery_room: Optional[str]
    dispense_time: datetime
    exceed_windows: List[tuple]  # [(start, end), ...]
    risk_level: str  # high / medium / low
    trace_link: List[str]  # 追溯路径说明