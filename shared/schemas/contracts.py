"""
Branch input/output contract definitions.
Strict interfaces between controller and branches.
No calculations, defaults hidden in logic, or implicit behavior.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..constants import HazardType, RiskLevel, TimeWindow, ConfidenceLevel, BranchType
from .geo import GeoContext
from .user import UserContext

@dataclass(frozen=True)
class BranchInput:
    """
    Standardized input contract for all branches.
    All branches receive the same input structure.
    """
    geo_context: GeoContext  # Where
    user_context: UserContext  # Who + Why
    hazard_type: HazardType  # What hazard
    time_window: TimeWindow  # When
    
    # Optional parameters (branch-specific)
    parameters: Dict[str, Any] = None
    
    # System metadata
    request_id: str = ""  # Unique identifier for the request
    controller_version: str = ""  # Controller version for compatibility
    
    def __post_init__(self):
        """Initialize parameters as empty dict if None."""
        if self.parameters is None:
            object.__setattr__(self, 'parameters', {})

@dataclass(frozen=True)
class BranchOutput:
    """
    Base output contract for all branches.
    All branches must return this structure.
    """
    # Identification
    branch_type: BranchType  # Which branch produced this output
    hazard_type: HazardType  # Which hazard this applies to
    request_id: str  # Echo of input request_id
    
    # Timestamps
    processing_start_time: datetime  # When branch started processing
    processing_end_time: datetime  # When branch finished processing
    
    # Results
    success: bool  # Whether processing succeeded
    error_message: Optional[str] = None  # Error details if not successful
    
    # Metadata for explainability and auditing
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        """Initialize metadata as empty dict if None."""
        if self.metadata is None:
            object.__setattr__(self, 'metadata', {})

@dataclass(frozen=True)
class RiskAssessmentOutput(BranchOutput):
    """
    Risk assessment branch specific output.
    Extends the base BranchOutput with risk-specific fields.
    """
    # Core risk metrics (explicit, no defaults)
    probability: Optional[float] = None  # 0-1 probability of occurrence
    risk_level: Optional[RiskLevel] = None  # Risk level categorization
    confidence: Optional[ConfidenceLevel] = None  # Confidence in assessment
    
    # Severity indicators
    expected_severity: Optional[str] = None  # Qualitative severity description
    potential_impact_radius_km: Optional[float] = None  # Geographic impact radius
    
    # Temporal aspects
    expected_onset_time: Optional[datetime] = None  # When hazard expected to begin
    expected_duration_hours: Optional[float] = None  # Expected duration
    
    # Additional risk components
    components: Dict[str, float] = None  # Sub-component scores (e.g., {"exposure": 0.8, "vulnerability": 0.6})
    
    def __post_init__(self):
        """Initialize components dict and validate probability if provided."""
        super().__post_init__()
        if self.components is None:
            object.__setattr__(self, 'components', {})
        if self.probability is not None and not (0 <= self.probability <= 1):
            raise ValueError(f"Probability {self.probability} must be between 0 and 1")

@dataclass(frozen=True)
class ResourceAllocationOutput(BranchOutput):
    """
    Resource allocation branch specific output.
    """
    recommended_resources: Dict[str, int] = None  # resource_type -> quantity
    priority_zones: List[str] = field(default_factory=list)  # region_ids in priority order
    estimated_response_time_hours: Optional[float] = None
    
    def __post_init__(self):
        """Initialize recommended_resources dict."""
        super().__post_init__()
        if self.recommended_resources is None:
            object.__setattr__(self, 'recommended_resources', {})

@dataclass(frozen=True)
class CommunicationOutput(BranchOutput):
    """
    Communication branch specific output.
    """
    message_templates: Dict[str, str] = None  # audience_type -> message_template
    recommended_channels: List[str] = field(default_factory=list)  # email, sms, broadcast, etc.
    urgency_level: Optional[str] = None
    
    def __post_init__(self):
        """Initialize message_templates dict."""
        super().__post_init__()
        if self.message_templates is None:
            object.__setattr__(self, 'message_templates', {})

# Registry of output types for validation
BRANCH_OUTPUT_TYPES = {
    BranchType.RISK_ASSESSMENT: RiskAssessmentOutput,
    BranchType.RESOURCE_ALLOCATION: ResourceAllocationOutput,
    BranchType.COMMUNICATION: CommunicationOutput,
    # Add other branch types as they are implemented
}
