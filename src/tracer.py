from typing import List, Optional, Dict
from datetime import datetime, timedelta
from src.models import BloodBag, BloodDispense, TemperatureLog, TraceResult
from src.config import ColdChainConfig

def generate_trace(
    bag_id: str,
    aligned_record,
    blood_bags: List[BloodBag],
    dispenses: List[BloodDispense],
    temperature_logs: List[TemperatureLog],
    config: ColdChainConfig
) -> Optional[TraceResult]:
    """生成血袋追溯链路"""
    # 找到血袋信息
    bag = next((b for b in blood_bags if b.bag_id == bag_id), None)
    if not bag:
        return None

    # 找到发放记录
    dispense = next((d for d in dispenses if d.bag_id == bag_id), None)
    if not dispense:
        return None

    # 构建追溯路径
    trace_link = [
        f"[血袋] {bag_id} ({bag.blood_type})，采血日期：{bag.collection_date.strftime('%Y-%m-%d')}",
        f"[储存] 冰箱 {bag.refrigerator_id}，位置：{get_fridge_location(bag.refrigerator_id)}",
        f"[发放] {dispense.dispense_time.strftime('%Y-%m-%d %H:%M')}，领取护士：{dispense.nurse_id}",
        f"[患者] 患者ID：{dispense.patient_id}，手术间：{dispense.surgery_room or '门诊'}",
    ]

    # 温控历史
    if aligned_record.exceed_windows:
        trace_link.append(f"[温控] 发放时存在 {len(aligned_record.exceed_windows)} 个超标窗口：")
        for i, (ws, we) in enumerate(aligned_record.exceed_windows):
            trace_link.append(f"  窗口{i+1}: {ws.strftime('%H:%M')}-{we.strftime('%H:%M')} (超标{(we-ws).seconds//60}分钟)")
    else:
        trace_link.append("[温控] 发血前后温控正常，无超标记录")

    # 风险说明
    if aligned_record.risk_level == "high":
        trace_link.append("[风险] 高风险 — 建议立即排查该血袋使用情况，联系科室关注患者状态")
    elif aligned_record.risk_level == "medium":
        trace_link.append("[风险] 中风险 — 建议将该血袋列入重点观察，关注患者体温和输血反应")
    else:
        trace_link.append("[风险] 低风险 — 温控合规，可正常追溯")

    return TraceResult(
        bag_id=bag_id,
        patient_id=dispense.patient_id,
        surgery_room=dispense.surgery_room,
        dispense_time=dispense.dispense_time,
        exceed_windows=aligned_record.exceed_windows,
        risk_level=aligned_record.risk_level,
        trace_link=trace_link
    )

def get_fridge_location(fridge_id: str) -> str:
    """获取冰箱位置描述"""
    locations = {
        "FRIDGE-001": "输血科A号冰箱",
        "FRIDGE-002": "输血科B号冰箱",
        "FRIDGE-003": "输血科C号冰箱",
    }
    return locations.get(fridge_id, "未知位置")