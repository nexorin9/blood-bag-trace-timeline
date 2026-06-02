import random
import math
from datetime import datetime, timedelta
from typing import List
from src.models import TemperatureLog, Refrigerator
from src.config import ColdChainConfig

def generate_temperature_logs(
    refrigerator_id: str,
    start: datetime,
    end: datetime,
    config: ColdChainConfig,
    abnormal: bool = False
) -> List[TemperatureLog]:
    """生成冰箱温度时间序列"""
    logs = []
    current = start
    interval_minutes = 5

    # 基础温度参数
    base_temp = random.uniform(3.5, 5.5)

    while current < end:
        # 正常波动
        noise = random.gauss(0, 0.3)
        temp = base_temp + noise

        if abnormal:
            # 注入异常：超标或探头故障
            event_type = random.random()
            if event_type < 0.1:
                # 持续超标（冰箱故障）
                temp = random.uniform(config.temp_max + 1, config.temp_max + 4)
            elif event_type < 0.15:
                # 探头故障（读数异常）
                temp = random.choice([-2, 15, 99])
            elif event_type < 0.2:
                # 开门导致暂时超标
                temp = random.uniform(config.temp_max + 0.5, config.temp_max + 2)

        is_exceeded = temp < config.temp_min or temp > config.temp_max
        logs.append(TemperatureLog(
            refrigerator_id=refrigerator_id,
            timestamp=current,
            temperature=round(temp, 2),
            is_exceeded=is_exceeded
        ))
        current += timedelta(minutes=interval_minutes)

    return logs

def generate_refrigerators(num: int, abnormal_ratio: float = 0.2) -> List[Refrigerator]:
    """生成冰箱列表"""
    fridges = []
    abnormal_count = max(1, int(round(num * abnormal_ratio)))  # 确保至少1台异常冰箱
    abnormal_ids = random.sample(range(1, num + 1), min(abnormal_count, num))

    for i in range(1, num + 1):
        fridges.append(Refrigerator(
            refrigerator_id=f"FRIDGE-{i:03d}",
            location=f"输血科{chr(64+i)}号冰箱",
            is_abnormal=i in abnormal_ids
        ))
    return fridges