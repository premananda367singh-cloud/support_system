"""
Shared exceptions for the disaster preparedness system.
"""

class DisasterPreparednessError(Exception):
    """Base exception for all system errors."""
    pass

class ValidationError(DisasterPreparednessError):
    """Input validation failed."""
    pass

class LocationResolutionError(DisasterPreparednessError):
    """Could not resolve location from input."""
    pass

class UserContextError(DisasterPreparednessError):
    """Could not resolve user context."""
    pass

class ConfigurationError(DisasterPreparednessError):
    """System configuration error."""
    pass

class BranchExecutionError(DisasterPreparednessError):
    """Branch execution failed."""
    pass
