# shared/schemas/branch1_contracts.py
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from shared.schemas.geo import GeoContext
from shared.constants import HazardType

@dataclass(frozen=True)
class GeoWeatherData:
    """Raw data fetched from external sources"""
    coordinates: Tuple[float, float]
    elevation: Optional[float]
    precipitation: Dict[str, float]  # {"current": 10.5, "24h_forecast": 45.2}
    temperature: Dict[str, float]
    wind_speed: Optional[float]
    soil_moisture: Optional[float]
    historical_events: List[Dict]  # Past disasters in area
    timestamp: datetime

@dataclass(frozen=True)
class CalculatedRisk:
    """Intermediate risk calculation"""
    hazard_type: HazardType
    raw_probability: float  # 0-1
    confidence: float  # 0-1
    severity_indicators: Dict[str, float]  # {"flood_depth": 2.5, "wind_speed": 45}
    time_to_peak: Optional[str]  # "24h", "48h"
    spatial_extent: Dict[str, float]  # {"radius_km": 15, "area_sqkm": 706}

@dataclass(frozen=True)
class RiskAssessmentOutput:
    """Final standardized output for controller"""
    hazard_type: HazardType
    probability_score: float  # 0-1 (validated)
    confidence_level: float  # 0-1
    time_horizons: Dict[str, float]  # {"6h": 0.1, "24h": 0.7, "72h": 0.4}
    severity_category: str  # "low", "medium", "high", "extreme"
    key_factors: Dict[str, float]  # Top 3 contributing factors
    readiness_implication: str  # "monitor", "prepare", "evacuate"
    model_version: str
    calculation_timestamp: datetime
