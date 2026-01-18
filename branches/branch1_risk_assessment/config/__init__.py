# branch1_risk_assessment/config/__init__.py
"""
Configuration management for Branch 1.
"""

import os
import yaml
from pathlib import Path

CONFIG_DIR = Path(__file__).parent

def load_config(config_name: str) -> dict:
    """Load YAML configuration file."""
    config_path = CONFIG_DIR / f"{config_name}.yaml"
    
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

# Load all configs at module level for easy access
try:
    DATA_SOURCES = load_config("data_sources")
    HAZARDS_CONFIG = load_config("hazards_config") 
    REGIONS_CONFIG = load_config("regions_config")
except FileNotFoundError as e:
    print(f"Warning: {e}")
    DATA_SOURCES = {}
    HAZARDS_CONFIG = {}
    REGIONS_CONFIG = {}

__all__ = [
    'DATA_SOURCES',
    'HAZARDS_CONFIG',
    'REGIONS_CONFIG',
    'load_config'
]