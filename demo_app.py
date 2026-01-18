# demo_app.py
"""
DEMO: Disaster Preparedness System
Shows controller-first architecture with AI UX layer
"""

import json
from datetime import datetime
from typing import Dict, Any
import sys
from pathlib import Path

# Add branches to path
sys.path.insert(0, str(Path(__file__).parent / "branches"))

class DemoController:
    """
    DEMO CONTROLLER: Shows the architecture working
    1. Receives user request
    2. Parses location/context
    3. Calls branches
    4. AI interprets for user
    """
    
    def __init__(self):
        print("🚀 Disaster Preparedness System - DEMO")
        print("Architecture: Controller-First with AI UX Layer\n")
        
        # Initialize branches
        from branches.branch1_risk_assessment.src.core.processor import RiskAssessmentProcessor
        self.risk_processor = RiskAssessmentProcessor()
        
        # Mock other branches
        self.branches = {
            "risk": self.risk_processor,
            "infrastructure": self._mock_infrastructure_branch,
            "communication": self._mock_communication_branch
        }
    
    def assess_risk(self, location: str, user_role: str, hazard: str, time_window: str = "24h"):
        """
        Main demo workflow showing the architecture.
        """
        print("="*60)
        print(f"ASSESSMENT REQUEST:")
        print(f"  User: {user_role}")
        print(f"  Location: {location}")
        print(f"  Hazard: {hazard}")
        print(f"  Time Window: {time_window}")
        print("="*60)
        
        # Step 1: Parse input (simplified for demo)
        parsed_input = {
            "location": location,
            "user_role": user_role,
            "hazard_type": hazard,
            "time_window": time_window,
            "timestamp": datetime.utcnow().isoformat(),
            "request_id": f"req_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        }
        
        # Step 2: Call branches (parallel in production)
        print("\n📡 Calling Analysis Branches...")
        
        # Branch 1: Risk Assessment
        print("\n1. 🔬 Risk Assessment Branch:")
        risk_output = self.branches["risk"].process(parsed_input)
        
        # Branch 2: Infrastructure (mock)
        print("\n2. 🏗️ Infrastructure Assessment Branch:")
        infra_output = self.branches["infrastructure"](parsed_input)
        
        # Branch 3: Communication (mock)
        print("\n3. 📢 Communication Branch:")
        comm_output = self.branches["communication"](parsed_input)
        
        # Step 3: AI Interpretation Layer
        print("\n" + "="*60)
        print("🤖 AI INTERPRETATION LAYER")
        print("="*60)
        print("(Tailoring output for user context)")
        
        final_output = self._ai_interpretation(
            risk_data=risk_output,
            infra_data=infra_output,
            user_role=user_role,
            hazard_type=hazard
        )
        
        return final_output
    
    def _mock_infrastructure_branch(self, input_data: Dict) -> Dict:
        """Mock infrastructure assessment."""
        print(f"   Analyzing infrastructure for {input_data['location']}")
        return {
            "shelters_available": 15,
            "hospitals_capacity": "75%",
            "roads_vulnerable": 8,
            "power_stations_at_risk": 2,
            "communication_towers": 12
        }
    
    def _mock_communication_branch(self, input_data: Dict) -> Dict:
        """Mock communication planning."""
        print(f"   Planning communication for {input_data['user_role']}")
        return {
            "channels": ["sms", "mobile_app", "radio"],
            "priority": "high",
            "template_ready": True
        }
    
    def _ai_interpretation(self, risk_data: Dict, infra_data: Dict, 
                          user_role: str, hazard_type: str) -> Dict:
        """
        AI layer that tailors output based on user role.
        In production: Uses LLM to generate appropriate messaging.
        """
        
        # Simple rule-based AI for demo
        if user_role.lower() == "citizen":
            # Citizen: Simple, actionable, panic-reduced
            message = self._format_for_citizen(risk_data, hazard_type)
            actions = [
                "Prepare emergency kit with 3 days of supplies",
                "Identify safe shelter locations",
                "Stay informed through official channels"
            ]
            tone = "calm, actionable"
            
        elif "authority" in user_role.lower() or "manager" in user_role.lower():
            # Authority: Technical, resource-focused
            message = self._format_for_authority(risk_data, infra_data, hazard_type)
            actions = [
                f"Activate {infra_data['shelters_available']} shelters",
                "Deploy emergency response teams",
                "Monitor critical infrastructure"
            ]
            tone = "technical, directive"
            
        else:
            # Default
            message = f"Risk level: {risk_data['risk_level'].upper()}"
            actions = ["Monitor situation", "Follow local advisories"]
            tone = "informative"
        
        return {
            "user_role": user_role,
            "risk_summary": {
                "level": risk_data["risk_level"],
                "score": risk_data["risk_score"],
                "confidence": risk_data["confidence"]
            },
            "ai_generated_message": message,
            "recommended_actions": actions,
            "communication_tone": tone,
            "infrastructure_status": infra_data,
            "timestamp": datetime.utcnow().isoformat(),
            
            # Architecture showcase
            "system_architecture": {
                "pattern": "controller-first",
                "ai_layer": "user_context_filtering",
                "branches_called": 3,
                "processing_flow": "parallel_branch → ai_aggregation"
            }
        }
    
    def _format_for_citizen(self, risk_data: Dict, hazard: str) -> str:
        """Format risk info for citizens (panic-reduced)."""
        level = risk_data["risk_level"]
        
        messages = {
            "low": f"The {hazard} risk is low. Normal activities can continue.",
            "moderate": f"There's a moderate {hazard} risk. Stay alert and review your emergency plan.",
            "high": f"High {hazard} risk detected. Prepare your emergency supplies and stay informed.",
            "extreme": f"Extreme {hazard} risk. Follow evacuation orders if issued. Stay safe."
        }
        
        return messages.get(level, f"{hazard.title()} risk level: {level}. Stay informed.")
    
    def _format_for_authority(self, risk_data: Dict, infra_data: Dict, hazard: str) -> str:
        """Format risk info for authorities (technical)."""
        return (
            f"{hazard.upper()} RISK ASSESSMENT\n"
            f"Level: {risk_data['risk_level'].upper()} ({risk_data['risk_score']:.1%})\n"
            f"Confidence: {risk_data['confidence']}\n"
            f"Infrastructure Status: {infra_data['shelters_available']} shelters available\n"
            f"Recommended: Activate Stage {self._get_response_stage(risk_data['risk_level'])} response"
        )
    
    def _get_response_stage(self, risk_level: str) -> int:
        """Determine response stage from risk level."""
        stages = {
            "low": 1,
            "moderate": 2,
            "high": 3,
            "extreme": 4
        }
        return stages.get(risk_level, 1)


# ============================================================================
# LLAMA INTEGRATION DEMO
# ============================================================================

class LlamaIntegrationDemo:
    """Shows how LLM would be integrated in production."""
    
    def __init__(self):
        print("\n" + "="*60)
        print("🧠 LLAMA INTEGRATION DEMO")
        print("="*60)
        print("(Showing how AI would process the output)")
    
    def generate_user_message(self, assessment_output: Dict) -> str:
        """
        Demo of LLM generating user-appropriate messages.
        In production: Calls actual LLM API.
        """
        user_role = assessment_output["user_role"]
        risk_level = assessment_output["risk_summary"]["level"]
        
        # Mock LLM prompt/response
        prompt = f"""
        User Role: {user_role}
        Risk Level: {risk_level}
        
        Generate a clear, appropriate message for this user.
        Key principles:
        1. Match technical level to user role
        2. Reduce panic for citizens
        3. Provide actionable steps
        4. Maintain professional tone for authorities
        """
        
        # Mock LLM response
        if "citizen" in user_role.lower():
            llm_response = f"""
            ⚠️ **Weather Alert for Your Area**
            
            Our system detects a {risk_level} risk level in your region.
            
            **What this means for you:**
            • Continue with normal activities but stay informed
            • Review your family emergency plan
            • Keep emergency supplies accessible
            
            **Stay informed through:**
            • Local weather radio
            • Official government alerts
            • Trusted news sources
            
            _This alert is generated by AI to provide clear, panic-reduced information._
            """
        else:
            llm_response = f"""
            🔴 **OPERATIONAL BRIEF: {risk_level.upper()} RISK LEVEL**
            
            **Assessment Summary:**
            • Risk Level: {risk_level.upper()}
            • Confidence: {assessment_output['risk_summary']['confidence']}
            • Infrastructure Status: {assessment_output['infrastructure_status']['shelters_available']} shelters available
            
            **Immediate Actions Required:**
            1. Activate Stage {self._get_response_stage(risk_level)} response protocol
            2. Deploy monitoring teams to critical infrastructure
            3. Prepare communication templates for public release
            
            **Resource Allocation:**
            • Emergency shelters: PREPARE
            • Response teams: STANDBY
            • Communication systems: TEST
            
            _Generated by AI disaster preparedness system_
            """
        
        return llm_response.strip()
    
    def _get_response_stage(self, risk_level: str) -> int:
        stages = {"low": 1, "moderate": 2, "high": 3, "extreme": 4}
        return stages.get(risk_level, 1)


# ============================================================================
# MAIN DEMO EXECUTION
# ============================================================================

def run_demo():
    """Run the complete demo showcasing the architecture."""
    print("\n" + "="*60)
    print("🌍 DISASTER PREPAREDNESS SYSTEM - LIVE DEMO")
    print("="*60)
    
    # Initialize controller
    controller = DemoController()
    
    # Demo scenarios
    scenarios = [
        {
            "location": "Delhi, India",
            "user": "citizen",
            "hazard": "flood",
            "time_window": "24h"
        },
        {
            "location": "Mumbai Coastal Region",
            "user": "emergency_manager",
            "hazard": "cyclone",
            "time_window": "48h"
        },
        {
            "location": "California",
            "user": "local_authority",
            "hazard": "wildfire",
            "time_window": "72h"
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n\n{'#'*60}")
        print(f"SCENARIO {i}: {scenario['user'].upper()} in {scenario['location']}")
        print(f"{'#'*60}")
        
        # Run assessment
        result = controller.assess_risk(
            location=scenario["location"],
            user_role=scenario["user"],
            hazard=scenario["hazard"],
            time_window=scenario["time_window"]
        )
        
        # Show LLM integration
        llama = LlamaIntegrationDemo()
        llm_message = llama.generate_user_message(result)
        
        print(f"\n📨 FINAL OUTPUT (AI-Tailored):")
        print("-" * 40)
        print(llm_message)
        print("-" * 40)
        
        # Show JSON structure (for technical review)
        print(f"\n📋 SYSTEM OUTPUT STRUCTURE:")
        print(json.dumps({
            "risk_summary": result["risk_summary"],
            "user_role": result["user_role"],
            "actions": result["recommended_actions"],
            "architecture": result["system_architecture"]
        }, indent=2))
        
        input("\nPress Enter for next scenario...")
    
    print("\n" + "="*60)
    print("🎉 DEMO COMPLETE")
    print("="*60)
    print("\nKey Architecture Shown:")
    print("1. ✅ Controller-First Design")
    print("2. ✅ Parallel Branch Processing")
    print("3. ✅ AI at UX Layer (No AI in predictions)")
    print("4. ✅ Role-Based Message Tailoring")
    print("5. ✅ Scalable Branch Pattern")
    print("\nReady for production with:")
    print("• Real hazard models in spatiotemporal_models/")
    print("• Actual LLM integration")
    print("• Infrastructure data APIs")
    print("• Multi-branch orchestration")


if __name__ == "__main__":
    run_demo()