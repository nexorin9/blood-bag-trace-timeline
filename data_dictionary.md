# 数据字典

## 数据库：blood_trace.db（SQLite）

### refrigerators（冰箱表）
| 字段 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| refrigerator_id | TEXT | 冰箱唯一编号 | FRIDGE-001 |
| location | TEXT | 冰箱位置描述 | 输血科A号冰箱 |
| temp_min | REAL | 温度下限（°C） | 2.0 |
| temp_max | REAL | 温度上限（°C） | 8.0 |

### blood_bags（血袋表）
| 字段 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| bag_id | TEXT | 血袋唯一编号 | BAG-2024-00001 |
| blood_type | TEXT | 血型 | A+ |
| collection_date | TEXT | 采血日期（ISO格式） | 2024-01-01 |
| refrigerator_id | TEXT | 储存冰箱编号 | FRIDGE-001 |
| status | TEXT | 状态：stored/dispensed/transfused/returned | stored |

### temperature_logs（温控日志表）
| 字段 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| id | INTEGER | 主键 | 1 |
| refrigerator_id | TEXT | 冰箱编号 | FRIDGE-001 |
| timestamp | TEXT | 时间戳（ISO格式） | 2024-01-01T10:00:00 |
| temperature | REAL | 温度值（°C） | 5.5 |
| is_exceeded | INTEGER | 是否超标（1=是，0=否） | 0 |

### dispenses（发血记录表）
| 字段 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| id | INTEGER | 主键 | 1 |
| bag_id | TEXT | 血袋编号 | BAG-2024-00001 |
| dispense_time | TEXT | 发放时间（ISO格式） | 2024-01-15T14:30:00 |
| nurse_id | TEXT | 领取护士编号 | NURSE-001 |
| patient_id | TEXT | 患者ID | PT-000001 |
| surgery_room | TEXT | 手术间编号（可为空） | OR-1 |

### aligned_records（对齐记录表）
| 字段 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| id | INTEGER | 主键 | 1 |
| bag_id | TEXT | 血袋编号 | BAG-2024-00001 |
| dispense_time | TEXT | 发放时间 | 2024-01-15T14:30:00 |
| issued_in_exceed | INTEGER | 是否在超标窗口内发放（1=是，0=否） | 1 |
| risk_level | TEXT | 风险等级：high/medium/low | medium |
| exceed_window_count | INTEGER | 超标窗口数量 | 2 |

## 索引说明
- temperature_logs: (refrigerator_id, timestamp) 联合索引
- aligned_records: (bag_id) 索引， (issued_in_exceed) 索引

## 数据生命周期
- 温控日志：每5分钟一条，约 12条/冰箱/小时
- 发血记录：按实际发放时间插入
- 对齐记录：每次模拟后重新计算