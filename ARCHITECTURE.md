# 系统架构

## 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                      CLI 交互层                              │
│  (main.py / query / report / batch)                         │
└───────────────────────┬─────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────┐
│                    业务引擎层                                 │
│  ┌─────────────┐ ┌─────────────┐ ┌──────────────┐            │
│  │ simulator   │ │  timeline   │ │   detector   │            │
│  │ (数据模拟)  │ │ (时间线对齐)│ │ (SPC/规则检测)│            │
│  └─────────────┘ └─────────────┘ └──────────────┘            │
│  ┌─────────────┐ ┌─────────────┐                             │
│  │   tracer    │ │  reporter   │                             │
│  │ (追溯链路)  │ │ (CLI报告)   │                             │
│  └─────────────┘ └─────────────┘                             │
└───────────────────────┬─────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────┐
│                    数据存储层                                 │
│  ┌─────────────────────────────────────────┐                 │
│  │  SQLite (data/blood_trace.db)          │                 │
│  │  - refrigerators                        │                 │
│  │  - blood_bags                          │                 │
│  │  - temperature_logs                    │                 │
│  │  - dispenses                           │                 │
│  │  - aligned_records                     │                 │
│  └─────────────────────────────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

## 数据流

1. **模拟模式（simulate）**:
   simulator.py → 生成冰箱、血袋、温控日志、发血记录
   → timeline.py → 时间线对齐
   → detector.py → 异常检测
   → tracer.py → 追溯链路生成
   → reporter.py → CLI彩色输出
   → db.py → SQLite持久化
   → export.py → Markdown报告

2. **查询模式（query）**:
   main.py --query --exceed → db.py → reporter.py → 控制台
   main.py --query --bag-id XXX → db.py → reporter.py → 控制台

3. **批量模式（batch）**:
   cli_batch.py → db.py → CSV导出 / 控制台

## 关键模块

| 模块 | 职责 | 输入 | 输出 |
|------|------|------|------|
| simulator.py | 生成模拟数据 | config | 冰箱/血袋/温控/发血记录 |
| timeline.py | 时间线对齐 | 温控日志+发血记录 | AlignedRecord列表 |
| detector.py | 异常检测 | AlignedRecord列表 | 超标血袋/SPC异常 |
| tracer.py | 追溯链路 | bag_id+AlignedRecord | TraceResult |
| reporter.py | CLI报告 | 各类结果对象 | Rich彩色输出 |
| db.py | SQLite持久化 | 各类数据 | 查询结果 |
| export.py | 报告导出 | 模拟结果 | Markdown文件 |

## 状态机

### 血袋状态机

```
stored → dispensed → transfused
              ↓
           returned
```

### 冰箱温控状态

```
normal (2-8°C) ↔ exceeded (<2°C or >8°C)
                      ↓
              连续10分钟 → 触发超标窗口
```

## 技术栈

- Python 3.11+（核心引擎）
- Rich（CLI彩色输出）
- SQLite（离线存储）
- PyYAML（配置管理）
- pytest（测试）