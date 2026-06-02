from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Tuple
from src.models import TemperatureLog, BloodDispense

@dataclass
class AlignedRecord:
    bag_id: str
    dispense_time: datetime
    exceed_windows: List[Tuple[datetime, datetime]]
    issued_in_exceed: bool
    risk_level: str  # high / medium / low

def detect_exceed_windows(
    logs: List[TemperatureLog],
    config
) -> List[Tuple[datetime, datetime]]:
    """检测连续超标窗口"""
    exceed_windows = []
    window_start = None

    for log in logs:
        if log.is_exceeded:
            if window_start is None:
                window_start = log.timestamp
        else:
            if window_start is not None:
                # 连续超标结束
                duration = (log.timestamp - window_start).total_seconds() / 60
                if duration >= config.cold_chain.exceed_window_minutes:
                    exceed_windows.append((window_start, log.timestamp))
                window_start = None

    return exceed_windows

def align_timeline(
    temperature_logs: List[TemperatureLog],
    dispense_records: List[BloodDispense],
    config
) -> List[AlignedRecord]:
    """将发血记录与温控时间线对齐"""
    # 先检测所有超标窗口
    all_exceed_windows = detect_exceed_windows(temperature_logs, config)

    aligned_records = []
    for record in dispense_records:
        # 找出该血袋发放时落在哪些超标窗口内
        record_exceed_windows = []
        for win_start, win_end in all_exceed_windows:
            if win_start <= record.dispense_time <= win_end:
                record_exceed_windows.append((win_start, win_end))

        issued_in_exceed = len(record_exceed_windows) > 0

        # 风险等级
        if len(record_exceed_windows) > 2:
            risk_level = "high"
        elif issued_in_exceed:
            risk_level = "medium"
        else:
            risk_level = "low"

        aligned_records.append(AlignedRecord(
            bag_id=record.bag_id,
            dispense_time=record.dispense_time,
            exceed_windows=record_exceed_windows,
            issued_in_exceed=issued_in_exceed,
            risk_level=risk_level
        ))

    return aligned_records