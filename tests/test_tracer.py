import pytest
from datetime import datetime, timedelta
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.models import BloodBag, BloodDispense, TemperatureLog, TraceResult
from src.tracer import generate_trace
from src.config import ColdChainConfig, AppConfig

@pytest.fixture
def config():
    cc = ColdChainConfig()
    sc = type('SC', (), {
        'num_refrigerators': 3,
        'num_bags': 100,
        'num_dispenses': 50,
        'start_date': '2024-01-01',
        'end_date': '2024-01-31',
        'abnormal_fridge_ratio': 0.2
    })()
    return AppConfig(cold_chain=cc, simulator=sc)

def test_generate_trace_with_exceed(config):
    bags = [BloodBag("BAG-001", "A+", datetime(2024,1,1), "FRIDGE-001", "dispensed")]
    dispenses = [BloodDispense("BAG-001", datetime(2024,1,15,14,0), "N001", "PT001", "OR-1")]
    logs = [
        TemperatureLog("FRIDGE-001", datetime(2024,1,15,13,0), 5.0, False),
        TemperatureLog("FRIDGE-001", datetime(2024,1,15,13,30), 9.0, True),
        TemperatureLog("FRIDGE-001", datetime(2024,1,15,14,0), 9.5, True),
        TemperatureLog("FRIDGE-001", datetime(2024,1,15,14,30), 5.0, False),
    ]

    from src.timeline import AlignedRecord
    aligned_rec = AlignedRecord(
        bag_id="BAG-001",
        dispense_time=datetime(2024,1,15,14,0),
        exceed_windows=[(datetime(2024,1,15,13,30), datetime(2024,1,15,14,30))],
        issued_in_exceed=True,
        risk_level="medium"
    )

    trace = generate_trace("BAG-001", aligned_rec, bags, dispenses, logs, config)
    assert trace is not None
    assert trace.bag_id == "BAG-001"
    assert trace.patient_id == "PT001"
    assert trace.surgery_room == "OR-1"
    assert trace.risk_level == "medium"
    assert len(trace.exceed_windows) == 1

def test_generate_trace_not_found(config):
    """查询不存在的血袋返回None"""
    bags = []
    dispenses = []
    logs = []

    from src.timeline import AlignedRecord
    aligned_rec = AlignedRecord(
        bag_id="BAG-NONE",
        dispense_time=datetime(2024,1,15,14,0),
        exceed_windows=[],
        issued_in_exceed=False,
        risk_level="low"
    )

    trace = generate_trace("BAG-NONE", aligned_rec, bags, dispenses, logs, config)
    assert trace is None

if __name__ == "__main__":
    pytest.main([__file__, '-v'])