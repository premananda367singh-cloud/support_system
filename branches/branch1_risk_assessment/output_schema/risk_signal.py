# output_schema/risk_signal.py - Updated version without pydantic
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
import datetime

class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    EXTREME = "extreme"

class PreparednessAction(str, Enum):
    MONITOR = "monitor"
    PREPARE = "prepare"
    ACTIVATE = "activate"
    EVACUATE = "evacuate"

@dataclass
class RiskSignal:
    """Risk assessment output signal."""
    hazard_type: str
    probability: float  # 0-1
    severity: RiskLevel
    location: str
    time_window: str
    confidence: float = 0.5
    factors: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    model_version: str = "1.0.0"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "risk_score": self.probability,
            "severity": self.severity.value,
            "confidence": self.confidence,
            "hazard_type": self.hazard_type,
            "location": self.location,
            "time_window": self.time_window,
            "key_factors": self.factors,
            "timestamp": self.timestamp,
            "model_version": self.model_version,
            "recommended_action": self.get_recommended_action().value
        }
    
    def get_recommended_action(self) -> PreparednessAction:
        """Determine preparedness action based on risk."""
        if self.probability < 0.3:
            return PreparednessAction.MONITOR
        elif self.probability < 0.6:
            return PreparednessAction.PREPARE
        elif self.probability < 0.8:
            return PreparednessAction.ACTIVATE
        else:
            return PreparednessAction.EVACUATE
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RiskSignal':
        """Create RiskSignal from dictionary."""
        return cls(
            hazard_type=data.get("hazard_type", "unknown"),
            probability=data.get("probability", 0.0),
            severity=RiskLevel(data.get("severity", "low")),
            location=data.get("location", ""),
            time_window=data.get("time_window", "24h"),
            confidence=data.get("confidence", 0.5),
            factors=data.get("factors", {}),
            timestamp=data.get("timestamp", datetime.datetime.now(datetime.timezone.utc).isoformat()),
            model_version=data.get("model_version", "1.0.0")
        )