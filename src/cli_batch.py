import argparse
import csv
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import load_config
from db import DatabaseManager
from datetime import datetime

def batch_query(config, top_n=None, export_csv=False, fridge_id=None):
    db = DatabaseManager(config.db_path)
    db.connect()

    records = db.query_exceed_bags()
    if not records:
        print("[yellow]无超标血袋记录[/yellow]")
        return

    if fridge_id:
        # Filter by fridge_id - need to join with blood_bags table
        cursor = db.conn.cursor()
        cursor.execute("""
            SELECT ar.* FROM aligned_records ar
            JOIN blood_bags bb ON ar.bag_id = bb.bag_id
            WHERE bb.refrigerator_id = ?
            ORDER BY ar.dispense_time
        """, (fridge_id,))
        records = [dict(row) for row in cursor.fetchall()]

    top_records = records[:top_n] if top_n else records

    try:
        from rich.console import Console
        console = Console()
        has_rich = True
    except ImportError:
        has_rich = False

    if has_rich:
        console.print(f"[bold]超标血袋查询结果（共 {len(records)} 个，显示前 {len(top_records)} 个）[/bold]")
    else:
        print(f"超标血袋查询结果（共 {len(records)} 个，显示前 {len(top_records)} 个）")

    if export_csv:
        csv_path = "data/exceed_bags.csv"
        os.makedirs("data", exist_ok=True)
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["bag_id", "dispense_time", "risk_level", "exceed_window_count"])
            writer.writeheader()
            for r in top_records:
                writer.writerow({
                    "bag_id": r["bag_id"],
                    "dispense_time": r["dispense_time"],
                    "risk_level": r["risk_level"],
                    "exceed_window_count": r["exceed_window_count"]
                })
        if has_rich:
            console.print(f"[green]CSV已导出: {csv_path}[/green]")
        else:
            print(f"CSV已导出: {csv_path}")

    for r in top_records:
        if has_rich:
            console.print(f"  {r['bag_id']} | {r['dispense_time']} | {r['risk_level']} | {r['exceed_window_count']}个窗口")
        else:
            print(f"  {r['bag_id']} | {r['dispense_time']} | {r['risk_level']} | {r['exceed_window_count']}个窗口")

    db.close()

def main():
    parser = argparse.ArgumentParser(description="批量查询超标血袋")
    parser.add_argument("--top", type=int, help="显示前N个")
    parser.add_argument("--csv", action="store_true", help="导出CSV")
    parser.add_argument("--fridge", type=str, help="过滤特定冰箱（如FRIDGE-001）")
    parser.add_argument("--config", type=str, default="config.yaml", help="配置文件路径")

    args = parser.parse_args()
    config = load_config(args.config)
    batch_query(config, args.top, args.csv, args.fridge)

if __name__ == "__main__":
    main()