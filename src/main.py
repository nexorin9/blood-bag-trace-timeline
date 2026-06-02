import argparse
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import load_config
from src.simulator import generate_temperature_logs, generate_refrigerators
from src.simulator_blood import generate_blood_bags, generate_dispense_records
from src.timeline import detect_exceed_windows, align_timeline
from src.detector import RuleDetector, SPCDetector
from src.tracer import generate_trace
from src.reporter import ReportGenerator
from src.export import export_report
from src.db import DatabaseManager
from src.models import BloodBag, BloodDispense, TemperatureLog
from rich.console import Console as RichConsole

def run_simulation(config, db_manager):
    """运行数据模拟 + 分析 + 报告"""
    console_print = RichConsole()
    console_print.print("[bold cyan]输血科冷链追溯模拟器[/bold cyan] — 初始化中...")

    # 1. 生成冰箱
    fridges = generate_refrigerators(config.simulator.num_refrigerators, config.simulator.abnormal_fridge_ratio)
    db_manager.save_refrigerators(fridges)
    console_print.print(f"[green]✓[/green] 生成 {len(fridges)} 台冰箱")

    # 2. 生成血袋
    fridge_ids = [f.refrigerator_id for f in fridges]
    bags = generate_blood_bags(config.simulator.num_bags, fridge_ids)
    db_manager.save_blood_bags(bags)
    console_print.print(f"[green]✓[/green] 生成 {len(bags)} 个血袋")

    # 3. 生成温控日志
    start = datetime.fromisoformat(config.simulator.start_date)
    end = datetime.fromisoformat(config.simulator.end_date)
    all_logs = []
    exceed_windows_all = []

    for fridge in fridges:
        logs = generate_temperature_logs(fridge.refrigerator_id, start, end, config.cold_chain, fridge.is_abnormal)
        all_logs.extend(logs)
        windows = detect_exceed_windows(logs, config)
        if windows:
            exceed_windows_all.extend(windows)

    db_manager.save_temperature_logs(all_logs)
    console_print.print(f"[green]✓[/green] 生成 {len(all_logs)} 条温控日志，含 {len(exceed_windows_all)} 个超标窗口")

    # 4. 生成发血记录
    dispenses = generate_dispense_records(bags, start, end, exceed_windows_all)
    db_manager.save_dispenses(dispenses)
    console_print.print(f"[green]✓[/green] 生成 {len(dispenses)} 条发血记录")

    # 5. 时间线对齐
    aligned = align_timeline(all_logs, dispenses, config)
    db_manager.save_aligned_records(aligned)
    console_print.print(f"[green]✓[/green] 对齐完成，发现 {len([r for r in aligned if r.issued_in_exceed])} 条超标发血")

    # 6. 生成报告
    reporter = ReportGenerator()

    console_print.print("\n[bold]===== 温控风险报告 =====[/bold]")
    rule_detector = RuleDetector()
    reporter.print_summary(aligned, rule_detector)

    exceed_records = rule_detector.detect(aligned)
    reporter.print_exceed_bags(exceed_records)

    spc_detector = SPCDetector()
    spc_anomalies = spc_detector.detect(aligned)
    reporter.print_spc_anomalies(spc_anomalies)

    # 7. 高风险追溯链路
    high_risk = sorted([r for r in aligned if r.risk_level == "high"], key=lambda x: x.dispense_time)[:5]
    high_risk_traces = []
    if high_risk:
        console_print.print("\n[bold]===== 高风险血袋追溯链路 =====[/bold]")
        for rec in high_risk:
            trace = generate_trace(rec.bag_id, rec, bags, dispenses, all_logs, config.cold_chain)
            if trace:
                high_risk_traces.append(trace)
                reporter.print_trace_result(trace)

    # 8. 导出报告文件
    report_path = export_report(aligned, spc_anomalies, high_risk_traces, bags, dispenses, all_logs, config)
    console_print.print(f"\n[green]报告已导出至: {report_path}[/green]")

    console_print.print(f"\n[bold cyan]模拟完成，数据已存入 {config.db_path}[/bold cyan]")
    return aligned, bags, dispenses, all_logs

def run_query(config, db_manager, bag_id=None, show_exceed=False):
    """查询模式"""
    console_print = RichConsole()

    if show_exceed:
        records = db_manager.query_exceed_bags()
        console_print.print(f"[bold]超标血袋列表（共 {len(records)} 个）[/bold]")
        for r in records:
            console_print.print(f"  {r['bag_id']} | {r['dispense_time']} | {r['risk_level']} | {r['exceed_window_count']}个窗口")
    elif bag_id:
        aligned_records_data = db_manager.query_all_aligned()
        console_print.print(f"[bold]查询血袋: {bag_id}[/bold]")
        for r in aligned_records_data:
            if r['bag_id'] == bag_id:
                console_print.print(f"  发放时间: {r['dispense_time']}")
                console_print.print(f"  风险等级: {r['risk_level']}")
                console_print.print(f"  超标窗口数: {r['exceed_window_count']}")
    else:
        console_print.print("[yellow]请指定 --bag-id 或 --exceed[/yellow]")

def main():
    parser = argparse.ArgumentParser(
        description="输血科冰箱温控-血袋追溯时间线",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python src/main.py --mode simulate
  python src/main.py --mode simulate --config config.yaml
  python src/main.py --mode query --exceed
  python src/main.py --mode query --bag-id BAG-2024-00001
        """
    )
    parser.add_argument("--mode", choices=["simulate", "query", "report"], default="simulate",
                        help="运行模式: simulate=模拟+分析, query=查询, report=生成报告")
    parser.add_argument("--bag-id", type=str, help="查询指定血袋追溯（query模式）")
    parser.add_argument("--exceed", action="store_true", help="显示所有超标血袋（query模式）")
    parser.add_argument("--config", type=str, help="配置文件路径（默认: config.yaml）")

    args = parser.parse_args()

    config = load_config(args.config)
    db_manager = DatabaseManager(config.db_path)
    db_manager.init_db()

    if args.mode == "simulate":
        run_simulation(config, db_manager)
    elif args.mode == "query":
        run_query(config, db_manager, args.bag_id, args.exceed)
    elif args.mode == "report":
        run_simulation(config, db_manager)

    db_manager.close()

if __name__ == "__main__":
    main()