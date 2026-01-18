# branch1_risk_assessment/__init__.py
"""
Branch 1: Risk Assessment Package
Physics-based disaster risk calculation engine.
"""

__version__ = "1.0.0"
__author__ = "Disaster Preparedness Team"

# Export main processor for controller discovery
from .src.core.processor import RiskAssessmentProcessor

# Branch metadata for controller registry
BRANCH_METADATA = {
    "id": "risk_assessment",
    "name": "Physics-Based Risk Assessment Engine",
    "version": __version__,
    "description": "Calculates disaster probabilities using geo-data and physical models",
    "supported_hazards": ["flood", "earthquake", "cyclone", "wildfire", "landslide"],
    "processor_class": RiskAssessmentProcessor,
    "enabled": True,
    "requires_geo_context": True,
    "output_schema": "risk_signal"
}

# Re-export for easy access
__all__ = [
    'RiskAssessmentProcessor',
    'BRANCH_METADATA',
    'config',
    'data_ingestion',
    'spatiotemporal_models', 
    'risk_scoring',
    'output_schema'
]