# 输血科冰箱温控-血袋追溯时间线

将冰箱温度日志和血袋发放记录按时间轴对齐，自动标记「温控超标窗口内发出的血袋」。当发生输血反应时，从血袋编号快速追溯患者信息、手术信息与温控历史，输出CLI彩色报告。离线优先设计。

## 功能特性

- 温控数据模拟层（多台冰箱×时间序列）
- 发血记录模拟层（血袋编号×患者×手术）
- 时间线对齐引擎
- 冷链异常检测（SPC/规则双模式）
- 追溯链路生成器
- CLI彩色报告输出（Rich表格+时间线图）
- SQLite离线存储

## 快速开始

```bash
pip install -r requirements.txt
python src/main.py --mode simulate --output report
python src/main.py --mode query --bag-id BAG-2024-001
```

## 项目结构

```
blood-bag-trace-timeline/
├── data/              # 模拟数据存储
├── templates/         # 报告模板
├── src/
│   ├── main.py        # 入口
│   ├── simulator.py   # 数据模拟层
│   ├── timeline.py    # 时间线对齐引擎
│   ├── detector.py    # 冷链异常检测
│   ├── tracer.py      # 追溯链路生成
│   └── reporter.py    # CLI报告输出
├── requirements.txt
└── README.md
```

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |