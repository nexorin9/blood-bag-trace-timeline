import pytest
from datetime import datetime
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.models import TemperatureLog, BloodBag, BloodDispense, Refrigerator

def test_temperature_log():
    log = TemperatureLog(
        refrigerator_id="FRIDGE-001",
        timestamp=datetime(2024, 1, 1, 10, 0),
        temperature=5.5,
        is_exceeded=False
    )
    assert log.refrigerator_id == "FRIDGE-001"
    assert log.temperature == 5.5
    assert not log.is_exceeded

def test_blood_bag():
    bag = BloodBag(
        bag_id="BAG-2024-00001",
        blood_type="A+",
        collection_date=datetime(2024, 1, 1),
        refrigerator_id="FRIDGE-001",
        status="stored"
    )
    assert bag.bag_id == "BAG-2024-00001"
    assert bag.blood_type == "A+"
    assert bag.status == "stored"

def test_blood_dispense():
    dispense = BloodDispense(
        bag_id="BAG-2024-00001",
        dispense_time=datetime(2024, 1, 15, 14, 30),
        nurse_id="NURSE-001",
        patient_id="PT-000001",
        surgery_room="OR-1"
    )
    assert dispense.bag_id == "BAG-2024-00001"
    assert dispense.nurse_id == "NURSE-001"

def test_refrigerator():
    fridge = Refrigerator(
        refrigerator_id="FRIDGE-001",
        location="输血科A号冰箱",
        temp_min=2.0,
        temp_max=8.0
    )
    assert fridge.refrigerator_id == "FRIDGE-001"
    assert fridge.temp_max == 8.0

if __name__ == "__main__":
    pytest.main([__file__, '-v'])