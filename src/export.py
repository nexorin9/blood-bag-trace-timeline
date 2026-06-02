from typing import List
from pathlib import Path
from src.timeline import AlignedRecord
from src.detector import RuleDetector, SPCDetector
from src.config import AppConfig
from datetime import datetime as dt

def export_report(
    aligned_records: List[AlignedRecord],
    spc_anomalies: List[dict],
    high_risk_traces: List,
    bags,
    dispenses,
    all_logs,
    config: AppConfig,
    output_path: str = "data/report.md"
):
    """导出 Markdown 格式报告"""
    rule_detector = RuleDetector()
    summary = rule_detector.summary(aligned_records)

    lines = []
    lines.append("# 输血科冷链追溯分析报告")
    lines.append(f"\n生成时间: {dt.now().strftime('%Y-%m-%d %H:%M:%S')}")

    lines.append("\n## 总体统计")
    lines.append(f"- 总发血记录: {summary['total_dispenses']}")
    lines.append(f"- 超标窗口内发血: {summary['exceed_dispenses']}")
    lines.append(f"- 超标率: {summary['exceed_rate']:.1%}")
    lines.append(f"- 高风险: {summary['high_risk']} | 中风险: {summary['medium_risk']} | 低风险: {summary['low_risk']}")

    lines.append("\n## 超标血袋列表")
    exceed_records = rule_detector.detect(aligned_records)
    if exceed_records:
        lines.append("| 血袋编号 | 发放时间 | 超标窗口数 | 风险等级 |")
        lines.append("|---|---|---|---|")
        for rec in sorted(exceed_records, key=lambda x: x.dispense_time):
            lines.append(f"| {rec.bag_id} | {rec.dispense_time.strftime('%Y-%m-%d %H:%M')} | {len(rec.exceed_windows)} | {rec.risk_level} |")
    else:
        lines.append("无在超标窗口内发出的血袋。")

    lines.append("\n## SPC异常日期")
    if spc_anomalies:
        lines.append("| 日期 | 超标率 | 控制限 | 发血总数 | 超标数 |")
        lines.append("|---|---|---|---|---|")
        for a in spc_anomalies:
            lines.append(f"| {a['date']} | {a['exceed_rate']:.1%} | {a['ucl']:.1%} | {a['total']} | {a['exceed_count']} |")
    else:
        lines.append("无SPC异常日期。")

    if high_risk_traces:
        lines.append("\n## 高风险追溯链路")
        for trace in high_risk_traces:
            lines.append(f"\n### {trace.bag_id}")
            for link in trace.trace_link:
                lines.append(f"- {link}")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return output_path