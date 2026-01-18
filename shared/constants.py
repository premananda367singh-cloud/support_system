"""
System-wide enumerations and canonical values.
All values are treated as read-only.
"""

from enum import Enum, StrEnum

class HazardType(StrEnum):
    """Canonical hazard types supported by the system."""
    FLOOD = "flood"
    EARTHQUAKE = "earthquake"
    CYCLONE = "cyclone"
    HEATWAVE = "heatwave"
    WILDFIRE = "wildfire"
    LANDSLIDE = "landslide"
    TSUNAMI = "tsunami"
    DROUGHT = "drought"
    OTHER = "other"

class RiskLevel(StrEnum):
    """Standardized risk levels."""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    EXTREME = "extreme"
    UNKNOWN = "unknown"

class TimeWindow(StrEnum):
    """Standard time windows for assessments."""
    IMMEDIATE = "1h"
    SHORT_TERM = "24h"
    MEDIUM_TERM = "72h"
    LONG_TERM = "7d"
    EXTENDED = "30d"

class SpatialResolution(StrEnum):
    """Spatial resolution levels."""
    LOCAL = "local"        # Point or small buffer (≤1km)
    REGIONAL = "regional"  # Polygon or larger buffer (≤100km)
    NATIONAL = "national"  # Country-level or large region
    CONTINENTAL = "continental"
    GLOBAL = "global"

class UserRole(StrEnum):
    """User roles in the system."""
    CITIZEN = "citizen"
    LOCAL_AUTHORITY = "local_authority"
    STATE_AUTHORITY = "state_authority"
    FEDERAL_AUTHORITY = "federal_authority"
    NGO = "ngo"
    RESEARCHER = "researcher"
    SYSTEM_ADMIN = "system_admin"

class AuthorityLevel(StrEnum):
    """Authority levels for governance routing."""
    LOW = "low"      # Read-only access, public data
    MEDIUM = "medium"  # Internal access, some privileged data
    HIGH = "high"    # Full access, all data and controls
    SYSTEM = "system"  # System-level operations

class BranchType(StrEnum):
    """Types of branches in the system."""
    RISK_ASSESSMENT = "risk_assessment"
    RESOURCE_ALLOCATION = "resource_allocation"
    COMMUNICATION = "communication"
    EVACUATION_PLANNING = "evacuation_planning"
    IMPACT_ANALYSIS = "impact_analysis"
    MITIGATION_PLANNING = "mitigation_planning"

class ConfidenceLevel(StrEnum):
    """Confidence levels for branch outputs."""
    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"
