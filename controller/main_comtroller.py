# controller.py (at project root - main entry point)
#!/usr/bin/env python3
"""
Main controller entry point for disaster preparedness system.
This is the public API that should be used by external code.
"""

import sys
import os
from typing import Dict, Any, Optional

# Add current directory to path
sys.path.insert(0, os.getcwd())

# Import the actual controller
from controller.src.core.controller import DisasterPreparednessController
from controller.src.core.input.location_resolver import LocationResolver
from controller.src.core.input.user_context import UserContextResolver


class Controller:
    """
    Public API for the disaster preparedness system controller.
    
    Usage:
        from controller import Controller
        controller = Controller()
        result = controller.assess_risk(location="new york city", 
                                       user="citizen", 
                                       hazard="flood")
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the controller.
        
        Args:
            config_path: Optional path to configuration file
        """
        self.config = self._load_config(config_path)
        self._controller = DisasterPreparednessController(self.config)
        self._location_resolver = LocationResolver(self.config.get('location', {}))
        self._user_resolver = UserContextResolver(self.config.get('user', {}))
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from file or use defaults."""
        default_config = {
            "location": {
                "buffer_radii": {
                    "local": 5.0,
                    "regional": 50.0,
                    "national": 500.0
                }
            },
            "user": {
                "default_role": "citizen"
            },
            "output": {
                "include_metadata": True
            }
        }
        
        if config_path and os.path.exists(config_path):
            try:
                import yaml
                with open(config_path, 'r') as f:
                    config = yaml.safe_load(f)
                    # Merge with defaults
                    default_config.update(config)
                    return default_config
            except Exception as e:
                print(f"Warning: Could not load config from {config_path}: {e}")
        
        return default_config
    
    def assess_risk(self,
                   location: Any,
                   user: Any,
                   hazard: str,
                   time_window: str = "24h",
                   request_id: Optional[str] = None,
                   **kwargs) -> Dict[str, Any]:
        """
        Main method to assess disaster risk.
        
        Args:
            location: Location input (string, coordinates, etc.)
            user: User input (role string, dict, etc.)
            hazard: Type of hazard (flood, earthquake, etc.)
            time_window: Assessment time window (24h, 72h, 7d)
            request_id: Optional request ID
            **kwargs: Additional parameters
            
        Returns:
            Assessment results
        """
        return self._controller.process_request(
            location_input=location,
            user_input=user,
            hazard_type=hazard,
            time_window=time_window,
            request_id=request_id,
            additional_params=kwargs
        )
    
    def resolve_location(self, location_input: Any, **kwargs) -> Dict[str, Any]:
        """
        Just resolve a location without full assessment.
        
        Args:
            location_input: Location to resolve
            **kwargs: Additional parameters for resolver
            
        Returns:
            Resolved location information
        """
        from shared.schemas.geo import GeoContext
        
        try:
            geo_context = self._location_resolver.resolve(location_input, **kwargs)
            return {
                "success": True,
                "location": {
                    "name": geo_context.primary_region.name,
                    "region_id": geo_context.primary_region.region_id,
                    "coordinates": (
                        geo_context.primary_region.center_point.lat,
                        geo_context.primary_region.center_point.lon
                    ) if geo_context.primary_region.center_point else None,
                    "resolution": geo_context.resolution.value
                },
                "metadata": geo_context.metadata
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def resolve_user(self, user_input: Any, **kwargs) -> Dict[str, Any]:
        """
        Just resolve a user context without full assessment.
        
        Args:
            user_input: User to resolve
            **kwargs: Additional parameters
            
        Returns:
            Resolved user information
        """
        try:
            user_context = self._user_resolver.resolve(user_input, **kwargs)
            return {
                "success": True,
                "user": {
                    "user_id": user_context.user_id,
                    "role": user_context.role.value,
                    "authority_level": user_context.authority_level.value,
                    "organization": user_context.organization,
                    "jurisdiction": user_context.jurisdiction
                },
                "metadata": user_context.metadata
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get information about the system."""
        from shared.constants import HazardType, TimeWindow, UserRole
        
        return {
            "system": "Disaster Preparedness System",
            "version": "0.1.0",
            "capabilities": {
                "supported_hazards": [h.value for h in HazardType],
                "time_windows": [t.value for t in TimeWindow],
                "user_roles": [r.value for r in UserRole]
            },
            "controller": {
                "input_resolvers": ["location", "user"],
                "output_builder": True,
                "mock_branches": True  # Will be False when real branches are added
            }
        }


# For backward compatibility
DisasterPreparednessSystem = Controller

if __name__ == "__main__":
    print("🌍 Disaster Preparedness System - Main Controller")
    print("=" * 50)
    print("\nThis is the main controller module.")
    print("Import and use it in your code:")
    print("\n  from controller import Controller")
    print("  controller = Controller()")
    print("  result = controller.assess_risk('new york city', 'citizen', 'flood')")
    print("\nOr use the CLI: python main.py 'new york city' citizen flood 24h")