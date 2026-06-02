from datetime import datetime, timedelta
from typing import List
from rich.console import Console
from src.models import TemperatureLog

console = Console()

def print_temperature_chart(
    logs: List[TemperatureLog],
    refrigerator_id: str,
    center_time: datetime,
    config
):
    """打印温控折线图（发血前后2小时）"""
    window_start = center_time - timedelta(hours=2)
    window_end = center_time + timedelta(hours=2)

    relevant = [l for l in logs if l.refrigerator_id == refrigerator_id and window_start <= l.timestamp <= window_end]
    if not relevant:
        return

    # 分桶：每10分钟一个点
    buckets = {}
    for log in relevant:
        bucket_key = log.timestamp.replace(minute=log.timestamp.minute // 10 * 10, second=0, microsecond=0)
        if bucket_key not in buckets:
            buckets[bucket_key] = []
        buckets[bucket_key].append(log.temperature)

    # 取平均值
    sorted_buckets = sorted(buckets.items())
    temps = [sum(v) / len(v) for k, v in sorted_buckets]
    times = [k.strftime("%H:%M") for k, v in sorted_buckets]

    # 绘制简易ASCII图
    min_temp = min(temps)
    max_temp = max(temps)
    temp_range = max_temp - min_temp if max_temp > min_temp else 1
    height = 10

    chart_lines = []
    for row in range(height, -1, -1):
        threshold_temp = min_temp + (temp_range * row / height)
        line = f"{threshold_temp:5.1f}C |"
        for t in temps:
            if t >= threshold_temp:
                if t > config.cold_chain.temp_max or t < config.cold_chain.temp_min:
                    line += "[red]█[/red]"
                else:
                    line += "▓"
            else:
                line += " "
        chart_lines.append(line)

    # X轴
    step = max(1, len(times) // 10)
    x_axis = "       |" + "".join([t[-2:] for t in times[::step]])

    console.print(f"\n[bold]冰箱 {refrigerator_id} 温度曲线[/bold]")
    console.print("阈值线: " + f"MAX={config.cold_chain.temp_max}C MIN={config.cold_chain.temp_min}C")
    for l in chart_lines:
        console.print(l)
    console.print(x_axis)

    # 标注发血时间
    marker = " " * 7 + "|"
    for t in times:
        if t == center_time.strftime("%H:%M"):
            marker += "★"
        else:
            marker += " "
    console.print(f"[magenta]{marker}[/magenta] 发血时间")