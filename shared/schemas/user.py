"""
User context schema definitions.
Captures who is requesting the assessment and their authority level.
No personalization logic, AI behavior, or policy enforcement.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime

from ..constants import UserRole, AuthorityLevel

@dataclass(frozen=True)
class UserContext:
    """
    Immutable user context object.
    Defines who is making the request and why (not what to do).
    """
    user_id: str  # Unique identifier for the user/system
    role: UserRole  # User's role in the system
    authority_level: AuthorityLevel  # Governance authority level
    
    # Request context (why this request is being made)
    request_purpose: str  # Short description of request purpose
    organization: Optional[str] = None  # Associated organization
    jurisdiction: Optional[str] = None  # Geographic jurisdiction
    
    # Timestamps
    request_time: datetime = None  # When the request was made
    
    # Additional context (for future extensibility)
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        """Initialize timestamps and metadata."""
        if self.request_time is None:
            object.__setattr__(self, 'request_time', datetime.utcnow())
        if self.metadata is None:
            object.__setattr__(self, 'metadata', {})
