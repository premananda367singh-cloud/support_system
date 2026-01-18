"""
Builds standardized responses from controller results.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime

import sys
import os

# Add project root for shared imports
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_dir))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from shared.constants import BranchType, RiskLevel


class ResponseBuilder:
    """
    Transforms raw branch results into standardized responses.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
    
    def build_response(self,
                      request_id: str,
                      input_summary: Dict[str, Any],
                      branch_results: Dict[str, Dict[str, Any]],
                      processing_time: float,
                      success: bool = True,
                      error: Optional[str] = None) -> Dict[str, Any]:
        """
        Build a standardized response from controller results.
        
        Args:
            request_id: Unique request identifier
            input_summary: Summary of inputs
            branch_results: Results from each branch
            processing_time: Time taken to process
            success: Whether request succeeded
            error: Error message if failed
            
        Returns:
            Standardized response dictionary
        """
        if not success:
            return self._build_error_response(request_id, error, processing_time)
        
        # Build successful response
        response = {
            "success": True,
            "request_id": request_id,
            "processing_time_seconds": round(processing_time, 3),
            "timestamp": datetime.now().isoformat(),
            "input_summary": input_summary,
            "branch_results": branch_results,
            "consolidated_assessment": self._consolidate_assessment(branch_results),
            "recommendations": self._generate_recommendations(branch_results),
            "metadata": {
                "controller_version": "0.1.0",
                "response_format": "v1",
                "branch_count": len(branch_results)
            }
        }
        
        return response
    
    def _build_error_response(self, request_id: str, error: str,
                            processing_time: float) -> Dict[str, Any]:
        """Build error response."""
        return {
            "success": False,
            "request_id": request_id,
            "error": error,
            "processing_time_seconds": round(processing_time, 3),
            "timestamp": datetime.now().isoformat(),
            "metadata": {
                "controller_version": "0.1.0",
                "error_type": "processing_error"
            }
        }
    
    def _consolidate_assessment(self, branch_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Create consolidated assessment from branch results."""
        consolidated = {
            "overall_risk": "unknown",
            "confidence": 0.0,
            "key_findings": [],
            "urgency": "low"
        }
        
        # Extract risk assessment if available
        risk_data = branch_results.get('risk_assessment', {})
        if risk_data.get('success'):
            consolidated['overall_risk'] = risk_data.get('risk_level', 'unknown')
            consolidated['confidence'] = risk_data.get('confidence', 0.0)
        
        # Extract key findings
        for branch_name, result in branch_results.items():
            if result.get('success'):
                finding = {
                    "branch": branch_name,
                    "status": "completed"
                }
                
                if branch_name == 'risk_assessment':
                    finding["risk_level"] = result.get('risk_level', 'unknown')
                    finding["probability"] = result.get('probability', 0.0)
                elif branch_name == 'communication':
                    finding["urgency"] = result.get('urgency', 'medium')
                elif branch_name == 'resource_allocation':
                    finding["resource_count"] = len(result.get('recommended_resources', {}))
                
                consolidated['key_findings'].append(finding)
        
        # Determine urgency
        risk_level = consolidated['overall_risk']
        if risk_level in ['high', 'extreme']:
            consolidated['urgency'] = 'high'
        elif risk_level == 'moderate':
            consolidated['urgency'] = 'medium'
        
        return consolidated
    
    def _generate_recommendations(self, branch_results: Dict[str, Dict[str, Any]]) -> List[str]:
        """Generate human-readable recommendations."""
        recommendations = []
        
        # Risk-based recommendations
        risk_data = branch_results.get('risk_assessment', {})
        if risk_data.get('success'):
            risk_level = risk_data.get('risk_level', 'unknown')
            
            if risk_level == 'high':
                recommendations.append("Immediate action required. Activate emergency protocols.")
                recommendations.append("Evacuate high-risk areas if advised.")
            elif risk_level == 'moderate':
                recommendations.append("Monitor situation closely. Prepare contingency plans.")
            elif risk_level == 'low':
                recommendations.append("Maintain regular monitoring. Review preparedness plans.")
        
        # Communication recommendations
        comm_data = branch_results.get('communication', {})
        if comm_data.get('success'):
            channels = comm_data.get('recommended_channels', [])
            if channels:
                recommendations.append(f"Use communication channels: {', '.join(channels)}")
        
        # Resource recommendations
        resource_data = branch_results.get('resource_allocation', {})
        if resource_data.get('success'):
            resources = resource_data.get('recommended_resources', {})
            if resources:
                recommendations.append(f"Prepare resources: {', '.join(resources.keys())}")
        
        # Default recommendation if none
        if not recommendations:
            recommendations.append("Continue regular monitoring and maintain preparedness.")
        
        return recommendations
