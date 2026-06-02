import sqlite3
import os
from typing import List, Dict, Optional, Any
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path: str = "data/blood_trace.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = None

    def connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row

    def close(self):
        if self.conn:
            self.conn.close()

    def init_db(self):
        self.connect()
        cursor = self.conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS refrigerators (
                refrigerator_id TEXT PRIMARY KEY,
                location TEXT,
                temp_min REAL,
                temp_max REAL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blood_bags (
                bag_id TEXT PRIMARY KEY,
                blood_type TEXT,
                collection_date TEXT,
                refrigerator_id TEXT,
                status TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS temperature_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                refrigerator_id TEXT,
                timestamp TEXT,
                temperature REAL,
                is_exceeded INTEGER
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dispenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bag_id TEXT,
                dispense_time TEXT,
                nurse_id TEXT,
                patient_id TEXT,
                surgery_room TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS aligned_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bag_id TEXT,
                dispense_time TEXT,
                issued_in_exceed INTEGER,
                risk_level TEXT,
                exceed_window_count INTEGER
            )
        ''')

        self.conn.commit()

    def save_refrigerators(self, fridges: List[Any]):
        cursor = self.conn.cursor()
        for f in fridges:
            cursor.execute(
                "INSERT OR REPLACE INTO refrigerators VALUES (?, ?, ?, ?)",
                (f.refrigerator_id, f.location, f.temp_min, f.temp_max)
            )
        self.conn.commit()

    def save_blood_bags(self, bags: List[Any]):
        cursor = self.conn.cursor()
        for b in bags:
            cursor.execute(
                "INSERT OR REPLACE INTO blood_bags VALUES (?, ?, ?, ?, ?)",
                (b.bag_id, b.blood_type, b.collection_date.isoformat(), b.refrigerator_id, b.status)
            )
        self.conn.commit()

    def save_temperature_logs(self, logs: List[Any]):
        cursor = self.conn.cursor()
        for log in logs:
            cursor.execute(
                "INSERT INTO temperature_logs (refrigerator_id, timestamp, temperature, is_exceeded) VALUES (?, ?, ?, ?)",
                (log.refrigerator_id, log.timestamp.isoformat(), log.temperature, 1 if log.is_exceeded else 0)
            )
        self.conn.commit()

    def save_dispenses(self, dispenses: List[Any]):
        cursor = self.conn.cursor()
        for d in dispenses:
            cursor.execute(
                "INSERT INTO dispenses (bag_id, dispense_time, nurse_id, patient_id, surgery_room) VALUES (?, ?, ?, ?, ?)",
                (d.bag_id, d.dispense_time.isoformat(), d.nurse_id, d.patient_id, d.surgery_room)
            )
        self.conn.commit()

    def save_aligned_records(self, records: List[Any]):
        cursor = self.conn.cursor()
        for r in records:
            cursor.execute(
                "INSERT INTO aligned_records (bag_id, dispense_time, issued_in_exceed, risk_level, exceed_window_count) VALUES (?, ?, ?, ?, ?)",
                (r.bag_id, r.dispense_time.isoformat(), 1 if r.issued_in_exceed else 0, r.risk_level, len(r.exceed_windows))
            )
        self.conn.commit()

    def query_bag(self, bag_id: str) -> Optional[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM aligned_records WHERE bag_id = ?", (bag_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def query_exceed_bags(self) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM aligned_records WHERE issued_in_exceed = 1 ORDER BY dispense_time"
        )
        return [dict(row) for row in cursor.fetchall()]

    def query_all_aligned(self) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM aligned_records ORDER BY dispense_time")
        return [dict(row) for row in cursor.fetchall()]