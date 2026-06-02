import pytest
import tempfile
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.db import DatabaseManager
from src.models import Refrigerator, BloodBag, BloodDispense, TemperatureLog
from datetime import datetime

@pytest.fixture
def temp_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    db = DatabaseManager(path)
    db.init_db()
    yield db
    db.close()
    if os.path.exists(path):
        os.unlink(path)

def test_init_db(temp_db):
    cursor = temp_db.conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    assert "refrigerators" in tables
    assert "blood_bags" in tables
    assert "temperature_logs" in tables
    assert "dispenses" in tables
    assert "aligned_records" in tables

def test_save_and_query_refrigerator(temp_db):
    fridge = Refrigerator("FRIDGE-001", "输血科A号冰箱", 2.0, 8.0)
    temp_db.save_refrigerators([fridge])

    cursor = temp_db.conn.cursor()
    cursor.execute("SELECT * FROM refrigerators WHERE refrigerator_id = 'FRIDGE-001'")
    row = cursor.fetchone()
    assert row is not None
    assert row[1] == "输血科A号冰箱"

def test_save_and_query_blood_bags(temp_db):
    bags = [
        BloodBag("BAG-001", "A+", datetime(2024,1,1), "FRIDGE-001", "stored"),
        BloodBag("BAG-002", "O-", datetime(2024,1,2), "FRIDGE-001", "dispensed"),
    ]
    temp_db.save_blood_bags(bags)

    cursor = temp_db.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM blood_bags")
    count = cursor.fetchone()[0]
    assert count == 2

def test_query_exceed_bags(temp_db):
    from datetime import datetime as dt
    cursor = temp_db.conn.cursor()
    cursor.execute(
        "INSERT INTO aligned_records (bag_id, dispense_time, issued_in_exceed, risk_level, exceed_window_count) VALUES (?, ?, ?, ?, ?)",
        ("BAG-001", dt.now().isoformat(), 1, "medium", 2)
    )
    cursor.execute(
        "INSERT INTO aligned_records (bag_id, dispense_time, issued_in_exceed, risk_level, exceed_window_count) VALUES (?, ?, ?, ?, ?)",
        ("BAG-002", dt.now().isoformat(), 0, "low", 0)
    )
    temp_db.conn.commit()

    exceed = temp_db.query_exceed_bags()
    assert len(exceed) == 1
    assert exceed[0]["bag_id"] == "BAG-001"

if __name__ == "__main__":
    pytest.main([__file__, '-v'])