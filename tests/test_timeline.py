import pytest
from datetime import datetime, timedelta
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.models import TemperatureLog, BloodDispense
from src.timeline import detect_exceed_windows, align_timeline, AlignedRecord
from src.config import ColdChainConfig

@pytest.fixture
def config():
    return type('Config', (), {
        'cold_chain': ColdChainConfig(exceed_window_minutes=10)
    })()

def test_detect_exceed_windows(config):
    logs = [
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 0), 5.0, False),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 5), 5.5, False),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 10), 10.0, True),  # 超标开始
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 15), 10.5, True),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 20), 4.0, False),  # 超标结束（20分钟）
    ]
    windows = detect_exceed_windows(logs, config)
    assert len(windows) == 1
    assert windows[0][0] == datetime(2024, 1, 1, 10, 10)
    assert windows[0][1] == datetime(2024, 1, 1, 10, 20)

def test_detect_exceed_windows_short_exceed(config):
    """不足10分钟的连续超标不应被检测为窗口"""
    logs = [
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 0), 5.0, False),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 5), 10.0, True),  # 超标但只有5分钟
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 10), 4.0, False),
    ]
    windows = detect_exceed_windows(logs, config)
    assert len(windows) == 0  # 不足10分钟，不算超标窗口

def test_align_timeline_with_exceed(config):
    logs = [
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 0), 5.0, False),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 5), 5.5, False),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 10), 10.0, True),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 15), 10.5, True),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 20), 4.0, False),
    ]
    dispenses = [
        BloodDispense("BAG-001", datetime(2024, 1, 1, 10, 12), "N001", "P001", "OR-1"),  # 在超标窗口内
    ]
    aligned = align_timeline(logs, dispenses, config)
    assert len(aligned) == 1
    assert aligned[0].issued_in_exceed == True
    assert aligned[0].risk_level == "medium"

def test_align_timeline_without_exceed(config):
    logs = [
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 0), 5.0, False),
        TemperatureLog("FRIDGE-001", datetime(2024, 1, 1, 10, 5), 5.5, False),
    ]
    dispenses = [
        BloodDispense("BAG-001", datetime(2024, 1, 1, 11, 0), "N001", "P001", "OR-1"),  # 不在超标窗口
    ]
    aligned = align_timeline(logs, dispenses, config)
    assert len(aligned) == 1
    assert aligned[0].issued_in_exceed == False
    assert aligned[0].risk_level == "low"

if __name__ == "__main__":
    pytest.main([__file__, '-v'])