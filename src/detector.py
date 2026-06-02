from typing import List, Dict
from src.timeline import AlignedRecord
import math

class SPCDetector:
    """用 SPC P-chart 检测发血超标率异常"""
    def __init__(self, control_limit_k: float = 3.0):
        self.k = control_limit_k

    def detect(self, aligned_records: List[AlignedRecord]) -> List[Dict]:
        """按日统计发血超标率，检测是否超控制限"""
        daily_stats = {}
        for rec in aligned_records:
            day = rec.dispense_time.date().isoformat()
            if day not in daily_stats:
                daily_stats[day] = {"total": 0, "exceed": 0}
            daily_stats[day]["total"] += 1
            if rec.issued_in_exceed:
                daily_stats[day]["exceed"] += 1

        anomalies = []
        if len(daily_stats) < 5:
            return anomalies

        # 计算总体超标率
        total_exceed = sum(d["exceed"] for d in daily_stats.values())
        total_records = sum(d["total"] for d in daily_stats.values())
        p_bar = total_exceed / total_records if total_records > 0 else 0

        # 计算每日控制限
        for day, stats in sorted(daily_stats.items()):
            n = stats["total"]
            if n < 5:
                continue
            sigma = math.sqrt(p_bar * (1 - p_bar) / n)
            ucl = p_bar + self.k * sigma

            p_i = stats["exceed"] / n if n > 0 else 0
            if p_i > ucl:
                anomalies.append({
                    "date": day,
                    "exceed_rate": round(p_i, 3),
                    "ucl": round(ucl, 3),
                    "total": n,
                    "exceed_count": stats["exceed"]
                })

        return anomalies

class RuleDetector:
    """规则检测：直接标记超标窗口内发出的血袋"""
    def __init__(self, min_exceed_minutes: int = 10):
        self.min_exceed_minutes = min_exceed_minutes

    def detect(self, aligned_records: List[AlignedRecord]) -> List[AlignedRecord]:
        """返回所有在超标窗口内发出的血袋"""
        return [rec for rec in aligned_records if rec.issued_in_exceed]

    def summary(self, records: List[AlignedRecord]) -> Dict:
        total = len(records)
        exceed = len([r for r in records if r.issued_in_exceed])
        return {
            "total_dispenses": total,
            "exceed_dispenses": exceed,
            "exceed_rate": round(exceed / total, 3) if total > 0 else 0,
            "high_risk": len([r for r in records if r.risk_level == "high"]),
            "medium_risk": len([r for r in records if r.risk_level == "medium"]),
            "low_risk": len([r for r in records if r.risk_level == "low"])
        }