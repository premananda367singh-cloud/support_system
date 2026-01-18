# controller/src/core/controller.py
"""
Main controller for disaster preparedness system.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

# Simple relative imports - we're in the same directory as input/
from .input.location_resolver import LocationResolver
from .input.user_context import UserContextResolver

# Import shared contracts
import sys
import os
# Add project root to path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))

from shared.schemas.contracts import BranchInput
from shared.schemas.geo import GeoContext
from shared.schemas.user import UserContext
from shared.constants import HazardType, TimeWindow, BranchType
from shared.errors import DisasterPreparednessError, ValidationError




class DisasterPreparednessController:
    """
    Main controller that:
    1. Resolves raw inputs to standardized contracts
    2. Routes requests to appropriate branches
    3. Orchestrates branch execution
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the controller.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        
        # Initialize components
        self.location_resolver = LocationResolver(
            config.get('location', {})
        )
        self.user_resolver = UserContextResolver(
            config.get('user', {})
        )
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
        
        self.logger.info("Controller initialized")
    
    def process_request(self,
                       location_input: Any,
                       user_input: Any,
                       hazard_type: str,
                       time_window: str = "24h",
                       request_id: Optional[str] = None,
                       additional_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Main entry point for processing requests.
        
        Args:
            location_input: Raw location input (string, coordinates, etc.)
            user_input: Raw user input (role string, dict, etc.)
            hazard_type: Type of hazard (e.g., "flood", "earthquake")
            time_window: Time window for assessment (e.g., "24h", "72h")
            request_id: Optional request ID for tracking
            additional_params: Optional additional parameters
            
        Returns:
            Dictionary with processing results
        """
        start_time = datetime.now()
        
        try:
            self.logger.info(f"Processing request: {request_id or 'no-id'}")
            
            # Step 1: Resolve inputs to standardized contracts
            self.logger.debug("Resolving user context...")
            user_context = self.user_resolver.resolve(
                user_input, 
                request_purpose=f"{hazard_type}_assessment"
            )
            
            self.logger.debug("Resolving location context...")
            geo_context = self.location_resolver.resolve(
                location_input,
                user_context=user_context
            )
            
            # Step 2: Validate hazard type and time window
            try:
                hazard_enum = HazardType(hazard_type.lower())
            except ValueError:
                raise ValidationError(f"Invalid hazard type: {hazard_type}")
            
            try:
                time_window_enum = TimeWindow(time_window.lower())
            except ValueError:
                raise ValidationError(f"Invalid time window: {time_window}")
            
            # Step 3: Create standardized branch input
            branch_input = BranchInput(
                geo_context=geo_context,
                user_context=user_context,
                hazard_type=hazard_enum,
                time_window=time_window_enum,
                request_id=request_id or self._generate_request_id(),
                controller_version="0.1.0",
                parameters=additional_params or {}
            )
            
            self.logger.info(f"Created BranchInput: {branch_input.request_id}")
            
            # Step 4: Determine which branches to execute
            branches_to_execute = self._determine_branches(branch_input)
            
            # Step 5: Execute branches (stub for now)
            branch_results = {}
            for branch_type in branches_to_execute:
                self.logger.debug(f"Executing branch: {branch_type.value}")
                try:
                    result = self._execute_branch_stub(branch_type, branch_input)
                    branch_results[branch_type.value] = result
                except Exception as e:
                    self.logger.error(f"Branch {branch_type.value} failed: {e}")
                    branch_results[branch_type.value] = {
                        "success": False,
                        "error": str(e)
                    }
            
            # Step 6: Prepare response
            processing_time = (datetime.now() - start_time).total_seconds()
            
            response = {
                "success": True,
                "request_id": branch_input.request_id,
                "processing_time_seconds": processing_time,
                "input_summary": {
                    "location": geo_context.primary_region.name,
                    "hazard": hazard_type,
                    "time_window": time_window,
                    "user_role": user_context.role.value,
                    "resolution": geo_context.resolution.value
                },
                "branch_results": branch_results,
                "metadata": {
                    "controller_version": "0.1.0",
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            self.logger.info(f"Request {branch_input.request_id} completed successfully")
            return response
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            self.logger.error(f"Request failed: {e}")
            
            return {
                "success": False,
                "error": str(e),
                "request_id": request_id or "unknown",
                "processing_time_seconds": processing_time,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "error_type": type(e).__name__
                }
            }
    
    def _determine_branches(self, branch_input: BranchInput) -> List[BranchType]:
        """
        Determine which branches should process this request.
        Simple routing logic for now.
        """
        branches = []
        
        # Always run risk assessment
        branches.append(BranchType.RISK_ASSESSMENT)
        
        # Run communication for all users
        branches.append(BranchType.COMMUNICATION)
        
        # Run resource allocation for authorities
        if branch_input.user_context.authority_level.value in ["medium", "high", "system"]:
            branches.append(BranchType.RESOURCE_ALLOCATION)
        
        # Run evacuation planning for high-risk scenarios
        if branch_input.hazard_type in [HazardType.FLOOD, HazardType.EARTHQUAKE, HazardType.CYCLONE]:
            branches.append(BranchType.EVACUATION_PLANNING)
        
        return branches
    
    def _execute_branch_stub(self, branch_type: BranchType, 
                           branch_input: BranchInput) -> Dict[str, Any]:
        """
        Stub method to execute a branch.
        In real implementation, this would call actual branch modules.
        """
        # For now, return mock results based on branch type
        if branch_type == BranchType.RISK_ASSESSMENT:
            return self._mock_risk_assessment(branch_input)
        elif branch_type == BranchType.COMMUNICATION:
            return self._mock_communication(branch_input)
        elif branch_type == BranchType.RESOURCE_ALLOCATION:
            return self._mock_resource_allocation(branch_input)
        elif branch_type == BranchType.EVACUATION_PLANNING:
            return self._mock_evacuation_planning(branch_input)
        else:
            return {
                "success": False,
                "error": f"Unknown branch type: {branch_type}"
            }
    
    def _mock_risk_assessment(self, branch_input: BranchInput) -> Dict[str, Any]:
        """Mock risk assessment results."""
        # Simple mock logic based on location and hazard
        location_name = branch_input.geo_context.primary_region.name.lower()
        
        if "new york" in location_name:
            risk_level = "high"
            probability = 0.7
        elif "london" in location_name:
            risk_level = "moderate"
            probability = 0.5
        else:
            risk_level = "low"
            probability = 0.3
        
        return {
            "success": True,
            "branch_type": "risk_assessment",
            "risk_level": risk_level,
            "probability": probability,
            "confidence": 0.8,
            "factors_considered": ["location", "hazard_type", "historical_data"],
            "metadata": {
                "is_mock": True,
                "note": "This is mock data for testing"
            }
        }
    
    def _mock_communication(self, branch_input: BranchInput) -> Dict[str, Any]:
        """Mock communication results."""
        user_role = branch_input.user_context.role.value
        
        if user_role == "citizen":
            message = "Public alert: Be prepared for potential disaster."
            channels = ["public_broadcast", "social_media"]
        else:
            message = "Official advisory: Monitor situation and prepare response."
            channels = ["internal_system", "email", "official_channels"]
        
        return {
            "success": True,
            "branch_type": "communication",
            "message_template": message,
            "recommended_channels": channels,
            "urgency": "medium",
            "metadata": {"is_mock": True}
        }
    
    def _mock_resource_allocation(self, branch_input: BranchInput) -> Dict[str, Any]:
        """Mock resource allocation results."""
        hazard = branch_input.hazard_type.value
        
        if hazard == "flood":
            resources = {"sandbags": 1000, "pumps": 20, "emergency_shelters": 5}
        elif hazard == "earthquake":
            resources = {"search_and_rescue_teams": 5, "medical_kits": 100, "temporary_housing": 10}
        else:
            resources = {"emergency_kits": 50, "communication_equipment": 10}
        
        return {
            "success": True,
            "branch_type": "resource_allocation",
            "recommended_resources": resources,
            "estimated_cost": 50000,
            "priority": "medium",
            "metadata": {"is_mock": True}
        }
    
    def _mock_evacuation_planning(self, branch_input: BranchInput) -> Dict[str, Any]:
        """Mock evacuation planning results."""
        return {
            "success": True,
            "branch_type": "evacuation_planning",
            "evacuation_zones": ["zone_a", "zone_b"],
            "shelter_locations": ["shelter_1", "shelter_2"],
            "estimated_evacuees": 1000,
            "metadata": {"is_mock": True}
        }
    
    def _generate_request_id(self) -> str:
        """Generate a simple request ID."""
        import time
        import random
        timestamp = int(time.time() * 1000)
        random_part = random.randint(1000, 9999)
        return f"req_{timestamp}_{random_part}"