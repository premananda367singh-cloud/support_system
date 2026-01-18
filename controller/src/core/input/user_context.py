# controller/src/input/user_context.py
"""
Simple user context resolver for testing.
"""

from typing import Dict, Any, Optional
from datetime import datetime

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from shared.schemas.user import UserContext
from shared.constants import UserRole, AuthorityLevel
from shared.errors import UserContextError


class UserContextResolver:
    """Simple user context resolver for testing."""
    
    # Simple role mapping
    ROLE_MAPPING = {
        "citizen": UserRole.CITIZEN,
        "public": UserRole.CITIZEN,
        "local": UserRole.LOCAL_AUTHORITY,
        "local_authority": UserRole.LOCAL_AUTHORITY,
        "state": UserRole.STATE_AUTHORITY,
        "state_authority": UserRole.STATE_AUTHORITY,
        "federal": UserRole.FEDERAL_AUTHORITY,
        "federal_authority": UserRole.FEDERAL_AUTHORITY,
        "ngo": UserRole.NGO,
        "researcher": UserRole.RESEARCHER,
        "admin": UserRole.SYSTEM_ADMIN,
        "system": UserRole.SYSTEM_ADMIN,
    }
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
    
    def resolve(self, 
                user_input: Any,
                request_purpose: str = "disaster_preparedness_assessment") -> UserContext:
        """
        Resolve user input to UserContext.
        Simple and reliable for testing.
        """
        if user_input is None:
            # Return anonymous citizen
            return self._create_anonymous_context(request_purpose)
        
        # If already a UserContext, return it
        if isinstance(user_input, UserContext):
            return user_input
        
        try:
            if isinstance(user_input, str):
                return self._resolve_from_string(user_input, request_purpose)
            elif isinstance(user_input, dict):
                return self._resolve_from_dict(user_input, request_purpose)
            else:
                # Default to anonymous
                return self._create_anonymous_context(request_purpose)
                
        except Exception as e:
            # Fallback to anonymous
            return self._create_anonymous_context(request_purpose)
    
    def _resolve_from_string(self, input_str: str, request_purpose: str) -> UserContext:
        """Resolve from role string."""
        input_lower = input_str.lower().strip()
        
        # Map role
        role = self.ROLE_MAPPING.get(input_lower, UserRole.CITIZEN)
        
        # Determine authority level
        authority = self._get_authority_for_role(role)
        
        return UserContext(
            user_id=f"user_{input_lower}",
            role=role,
            authority_level=authority,
            request_purpose=request_purpose,
            metadata={"resolved_from": "string"}
        )
    
    def _resolve_from_dict(self, input_dict: Dict, request_purpose: str) -> UserContext:
        """Resolve from dictionary."""
        # Get user ID
        user_id = input_dict.get('user_id', f"user_{hash(str(input_dict))}")
        
        # Get role
        role_str = input_dict.get('role', 'citizen')
        role = self.ROLE_MAPPING.get(role_str.lower(), UserRole.CITIZEN)
        
        # Get or infer authority
        if 'authority_level' in input_dict:
            try:
                authority = AuthorityLevel(input_dict['authority_level'].lower())
            except ValueError:
                authority = self._get_authority_for_role(role)
        else:
            authority = self._get_authority_for_role(role)
        
        return UserContext(
            user_id=user_id,
            role=role,
            authority_level=authority,
            request_purpose=request_purpose,
            organization=input_dict.get('organization'),
            jurisdiction=input_dict.get('jurisdiction'),
            metadata={"resolved_from": "dict"}
        )
    
    def _get_authority_for_role(self, role: UserRole) -> AuthorityLevel:
        """Get default authority level for a role."""
        if role == UserRole.CITIZEN:
            return AuthorityLevel.LOW
        elif role == UserRole.RESEARCHER:
            return AuthorityLevel.LOW
        elif role == UserRole.NGO:
            return AuthorityLevel.MEDIUM
        elif role == UserRole.LOCAL_AUTHORITY:
            return AuthorityLevel.MEDIUM
        elif role == UserRole.STATE_AUTHORITY:
            return AuthorityLevel.HIGH
        elif role == UserRole.FEDERAL_AUTHORITY:
            return AuthorityLevel.HIGH
        elif role == UserRole.SYSTEM_ADMIN:
            return AuthorityLevel.SYSTEM
        else:
            return AuthorityLevel.LOW
    
    def _create_anonymous_context(self, request_purpose: str) -> UserContext:
        """Create anonymous user context."""
        return UserContext(
            user_id="anonymous_public",
            role=UserRole.CITIZEN,
            authority_level=AuthorityLevel.LOW,
            request_purpose=request_purpose,
            metadata={"is_anonymous": True}
        )