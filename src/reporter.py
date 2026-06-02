from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree
from typing import List, Dict
from datetime import timedelta
from src.timeline import AlignedRecord
from src.tracer import TraceResult

console = Console()

class ReportGenerator:
    def __init__(self):
        self.console = console

    def print_summary(self, aligned_records: List[AlignedRecord], rule_detector):
        """打印总体统计表格"""
        summary = rule_detector.summary(aligned_records)

        table = Table(title="[bold]发血记录温控风险统计[/bold]")
        table.add_column("指标", style="cyan")
        table.add_column("数值", style="magenta")

        table.add_row("总发血记录", str(summary["total_dispenses"]))
        table.add_row("超标窗口内发血", str(summary["exceed_dispenses"]))
        table.add_row("超标率", f"{summary['exceed_rate']:.1%}")
        table.add_row("高风险血袋", f"[red]{summary['high_risk']}[/red]")
        table.add_row("中风险血袋", f"[yellow]{summary['medium_risk']}[/yellow]")
        table.add_row("低风险血袋", f"[green]{summary['low_risk']}[/green]")

        self.console.print(table)

    def print_spc_anomalies(self, anomalies: List[Dict]):
        """打印SPC异常日期表"""
        if not anomalies:
            self.console.print("[green]SPC检测：无异常日期（发血超标率均在控制限内）[/green]")
            return

        table = Table(title="[bold red]SPC异常日期（超标率超控制限）[/bold red]")
        table.add_column("日期", style="cyan")
        table.add_column("超标率", style="magenta")
        table.add_column("控制限(UCL)", style="yellow")
        table.add_column("发血总数", style="white")
        table.add_column("超标发血数", style="red")

        for a in anomalies:
            table.add_row(
                a["date"],
                f"[red]{a['exceed_rate']:.1%}[/red]",
                f"{a['ucl']:.1%}",
                str(a["total"]),
                f"[red]{a['exceed_count']}[/red]"
            )

        self.console.print(table)

    def print_exceed_bags(self, exceed_records: List[AlignedRecord]):
        """打印超标血袋列表"""
        if not exceed_records:
            self.console.print("[green]无在超标窗口内发出的血袋[/green]")
            return

        table = Table(title=f"[bold red]超标窗口内发出的血袋（共{len(exceed_records)}个）[/bold red]")
        table.add_column("血袋编号", style="cyan")
        table.add_column("发放时间", style="white")
        table.add_column("超标窗口数", style="magenta")
        table.add_column("风险等级", style="yellow")

        for rec in sorted(exceed_records, key=lambda x: x.dispense_time):
            risk_color = {"high": "red", "medium": "yellow", "low": "green"}.get(rec.risk_level, "white")
            table.add_row(
                rec.bag_id,
                rec.dispense_time.strftime("%Y-%m-%d %H:%M"),
                str(len(rec.exceed_windows)),
                f"[{risk_color}]{rec.risk_level.upper()}[/{risk_color}]"
            )

        self.console.print(table)

    def print_trace_result(self, trace: TraceResult):
        """打印追溯链路"""
        tree = Tree(f"[bold cyan]追溯链路: {trace.bag_id}[/bold cyan]")
        for line in trace.trace_link:
            tree.add(line)
        self.console.print(Panel(tree, title="[bold]追溯报告[/bold]", expand=False))

    def print_timeline(self, temperature_logs, aligned_record, config):
        """打印温控时间线ASCII图（发血前后2小时）"""
        t_center = aligned_record.dispense_time
        window_start = t_center - timedelta(hours=2)
        window_end = t_center + timedelta(hours=2)

        relevant_logs = [
            log for log in temperature_logs
            if window_start <= log.timestamp <= window_end
        ]

        if not relevant_logs:
            self.console.print("[yellow]时间线数据不足[/yellow]")
            return

        self.console.print(f"\n[bold]温控时间线（发血时间: {t_center.strftime('%H:%M')})[/bold]")

        # 绘制简易时间线
        line = " " * 10
        for log in relevant_logs:
            time_str = log.timestamp.strftime("%H:%M")
            if log.is_exceeded:
                char = "[red]█[/red]"
            else:
                char = "[green]▓[/green]"
            line += f"{time_str}:{char} "

        self.console.print(Panel(line, title="温度变化（█=超标, ▓=正常）"))

        # 标注发血时间点
        dispense_marker = f"\n{' ' * 10}→ [bold magenta]发血时间: {t_center.strftime('%H:%M')}[/bold magenta]"
        self.console.print(dispense_marker)