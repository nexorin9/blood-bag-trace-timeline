import random
from datetime import datetime, timedelta
from typing import List, Tuple
from src.models import BloodBag, BloodDispense

BLOOD_TYPES = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
NURSE_IDS = [f"NURSE-{i:03d}" for i in range(1, 21)]
PATIENT_IDS = [f"PT-{i:06d}" for i in range(1, 501)]
SURGERY_ROOMS = [f"OR-{i}" for i in range(1, 11)] + [None] * 3  # 30%无手术间

def generate_blood_bags(num: int, refrigerator_ids: List[str]) -> List[BloodBag]:
    """生成血袋列表"""
    bags = []
    start_date = datetime(2024, 1, 1)
    for i in range(num):
        collection_days = random.randint(1, 35)  # 采血后1-35天
        bags.append(BloodBag(
            bag_id=f"BAG-2024-{i+1:05d}",
            blood_type=random.choice(BLOOD_TYPES),
            collection_date=start_date + timedelta(days=collection_days),
            refrigerator_id=random.choice(refrigerator_ids),
            status="stored"
        ))
    return bags

def generate_dispense_records(
    bags: List[BloodBag],
    start: datetime,
    end: datetime,
    exceed_windows: List[Tuple[datetime, datetime]],
    ratio_in_exceed: float = 0.3
) -> List[BloodDispense]:
    """生成发血记录，部分发血时间在超标窗口内"""
    dispenses = []
    remaining_bags = [b for b in bags if b.status == "stored"]
    target_count = min(len(remaining_bags), int(len(bags) * 0.5))

    # 选择一部分在超标窗口内发放
    exceed_bags = remaining_bags[:int(target_count * ratio_in_exceed)]
    normal_bags = remaining_bags[int(target_count * ratio_in_exceed):target_count]

    # 在超标窗口内的发血
    current = start + timedelta(days=random.randint(0, 5))
    for idx, bag in enumerate(exceed_bags):
        if len(dispenses) >= target_count:
            break
        # 选择超标窗口内的某个时间
        if exceed_windows and idx < len(exceed_windows):
            win = exceed_windows[idx % len(exceed_windows)]
            win_duration_min = (win[1] - win[0]).seconds // 60
            dispense_time = win[0] + timedelta(minutes=random.randint(0, max(1, win_duration_min - 1)))
        else:
            dispense_time = start + timedelta(days=random.randint(5, 30))
        bag.status = "dispensed"
        dispenses.append(BloodDispense(
            bag_id=bag.bag_id,
            dispense_time=dispense_time,
            nurse_id=random.choice(NURSE_IDS),
            patient_id=random.choice(PATIENT_IDS),
            surgery_room=random.choice(SURGERY_ROOMS)
        ))

    # 正常发放
    for bag in normal_bags:
        if len(dispenses) >= target_count:
            break
        dispense_time = start + timedelta(days=random.randint(5, 30))
        bag.status = "dispensed"
        dispenses.append(BloodDispense(
            bag_id=bag.bag_id,
            dispense_time=dispense_time,
            nurse_id=random.choice(NURSE_IDS),
            patient_id=random.choice(PATIENT_IDS),
            surgery_room=random.choice(SURGERY_ROOMS)
        ))

    return dispenses