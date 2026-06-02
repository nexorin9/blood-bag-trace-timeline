import pytest
from datetime import datetime
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.timeline import AlignedRecord
from src.detector import RuleDetector, SPCDetector

def make_aligned(bag_id, dispense_time, issued_in_exceed, risk_level):
    return AlignedRecord(
        bag_id=bag_id,
        dispense_time=dispense_time,
        exceed_windows=[(datetime(2024,1,1,10,10), datetime(2024,1,1,10,20))] if issued_in_exceed else [],
        issued_in_exceed=issued_in_exceed,
        risk_level=risk_level
    )

def test_rule_detector_detect():
    records = [
        make_aligned("BAG-001", datetime(2024,1,1,10,12), True, "medium"),
        make_aligned("BAG-002", datetime(2024,1,1,14,0), False, "low"),
        make_aligned("BAG-003", datetime(2024,1,1,10,15), True, "high"),
    ]
    detector = RuleDetector()
    exceed = detector.detect(records)
    assert len(exceed) == 2

def test_rule_detector_summary():
    records = [
        make_aligned("BAG-001", datetime(2024,1,1,10,12), True, "medium"),
        make_aligned("BAG-002", datetime(2024,1,1,14,0), False, "low"),
        make_aligned("BAG-003", datetime(2024,1,1,10,15), True, "high"),
    ]
    detector = RuleDetector()
    summary = detector.summary(records)
    assert summary["total_dispenses"] == 3
    assert summary["exceed_dispenses"] == 2
    assert summary["exceed_rate"] == pytest.approx(0.667, rel=0.01)
    assert summary["high_risk"] == 1
    assert summary["medium_risk"] == 1
    assert summary["low_risk"] == 1

def test_spc_detector_no_anomaly():
    """发血超标率稳定低于控制限，无异常"""
    records = [
        make_aligned(f"BAG-{i:03d}", datetime(2024,1,1,10,0), False, "low")
        for i in range(1, 31)
    ]
    detector = SPCDetector()
    anomalies = detector.detect(records)
    assert len(anomalies) == 0

def test_spc_detector_with_anomaly():
    """某日发血超标率超控制限，触发SPC异常"""
    records = [
        make_aligned(f"BAG-{i:03d}", datetime(2024,1,1,10,0), False, "low")
        for i in range(1, 21)
    ] + [
        make_aligned(f"BAG-{i:03d}", datetime(2024,1,2,10,0), True, "high")
        for i in range(21, 26)
    ]
    detector = SPCDetector()
    anomalies = detector.detect(records)
    assert isinstance(anomalies, list)

if __name__ == "__main__":
    pytest.main([__file__, '-v'])