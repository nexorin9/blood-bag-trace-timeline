import os
import yaml
from dataclasses import dataclass
from typing import Optional

@dataclass
class ColdChainConfig:
    temp_min: float = 2.0
    temp_max: float = 8.0
    exceed_window_minutes: int = 10  # 连续超标10分钟才算超标
    max_traces_display: int = 50

@dataclass
class SimulatorConfig:
    num_refrigerators: int = 3
    num_bags: int = 100
    num_dispenses: int = 50
    start_date: str = "2024-01-01"
    end_date: str = "2024-01-31"
    abnormal_fridge_ratio: float = 0.2  # 20%冰箱有温控异常

@dataclass
class AppConfig:
    cold_chain: ColdChainConfig
    simulator: SimulatorConfig
    db_path: str = "data/blood_trace.db"
    output_format: str = "rich"  # rich / plain / json

DEFAULT_CONFIG = AppConfig(
    cold_chain=ColdChainConfig(),
    simulator=SimulatorConfig(),
    db_path="data/blood_trace.db"
)

def load_config(config_path: Optional[str] = None) -> AppConfig:
    if config_path and os.path.exists(config_path):
        with open(config_path) as f:
            data = yaml.safe_load(f)
            # 简单覆盖
            cc = ColdChainConfig(**data.get('cold_chain', {}))
            sc = SimulatorConfig(**data.get('simulator', {}))
            return AppConfig(
                cold_chain=cc,
                simulator=sc,
                db_path=data.get('db_path', 'data/blood_trace.db')
            )
    return DEFAULT_CONFIG