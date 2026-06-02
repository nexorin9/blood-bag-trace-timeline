# Blood Bag Trace Timeline - Transfusion冰箱温控-血袋追溯时间线

Aligns refrigerator temperature logs and blood bag dispensing records on a timeline, automatically flagging blood bags dispensed during "temperature control exceeded windows". When a transfusion reaction occurs, quickly trace patient information, surgical information, and temperature control history from the bag ID, outputting a CLI color report. Offline-first design.

## Features

- Temperature data simulation layer (multiple refrigerators x time series)
- Blood dispensing record simulation layer (bag ID x patient x surgery)
- Timeline alignment engine
- Cold chain anomaly detection (SPC/rule dual mode)
- Trace chain generator
- CLI color report output (Rich tables + timeline graph)
- SQLite offline storage

## Quick Start

```bash
pip install -r requirements.txt
python src/main.py --mode simulate --output report
python src/main.py --mode query --bag-id BAG-2024-001
```

## Project Structure

```
blood-bag-trace-timeline/
├── data/              # Simulated data storage
├── templates/         # Report templates
├── src/
│   ├── main.py        # Entry point
│   ├── simulator.py   # Data simulation layer
│   ├── timeline.py    # Timeline alignment engine
│   ├── detector.py    # Cold chain anomaly detection
│   ├── tracer.py      # Trace chain generator
│   └── reporter.py    # CLI report output
├── requirements.txt
└── README.md
```

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
