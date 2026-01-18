# branches/branch1_risk_assessment/main.py

import argparse
import json
from datetime import datetime
from typing import Dict, Any

from risk_scoring.probability_engine import RiskProbabilityEngine
from data_ingestion.static_resources.osm_loader import OSMLoader
from output_schema.risk_signal import RiskSignal

def main():
    """Main entry point for Branch 1"""
    parser = argparse.ArgumentParser(description="Branch 1: Risk Assessment")
    parser.add_argument("--location", type=str, required=True, 
                       help="Location name or coordinates")
    parser.add_argument("--hazard", type=str, default="flood",
                       help="Hazard type (flood, earthquake, cyclone)")
    parser.add_argument("--output", type=str, default="risk_output.json",
                       help="Output file path")
    
    args = parser.parse_args()
    
    print(f"Starting risk assessment for {args.location} - {args.hazard}")
    
    try:
        # Initialize components
        engine = RiskProbabilityEngine()
        osm_loader = OSMLoader()
        
        # Step 1: Get location data
        location_data = get_location_data(args.location, osm_loader)
        
        # Step 2: Get hazard data (simulated for now)
        hazard_data = get_hazard_data(args.hazard, location_data)
        
        # Step 3: Calculate risk
        risk_signal = engine.calculate_risk(
            location_data=location_data,
            hazard_data=hazard_data
        )
        
        # Step 4: Save output
        output_data = risk_signal.dict()
        with open(args.output, 'w') as f:
            json.dump(output_data, f, indent=2, default=str)
        
        print(f"✓ Risk assessment complete")
        print(f"  Risk Score: {risk_signal.risk_score:.3f}")
        print(f"  Confidence: {risk_signal.risk_confidence:.3f}")
        print(f"  Population at Risk: {risk_signal.population_at_risk:,}")
        print(f"  Output saved to: {args.output}")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        raise

def get_location_data(location: str, osm_loader: OSMLoader) -> Dict[str, Any]:
    """Get data for a location"""
    # Simplified - would integrate with geocoding service
    bbox = (77.1, 28.5, 77.2, 28.6)  # Example: Delhi area
    
    infrastructure = osm_loader.get_region_infrastructure(
        bbox, ["hospitals", "schools", "roads"]
    )
    
    return {
        "name": location,
        "bbox": bbox,
        "centroid": (77.15, 28.55),
        "geojson": {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [bbox[0], bbox[1]],
                    [bbox[2], bbox[1]],
                    [bbox[2], bbox[3]],
                    [bbox[0], bbox[3]],
                    [bbox[0], bbox[1]]
                ]]
            },
            "properties": {"name": location}
        },
        "infrastructure": infrastructure,
        "population": 1500000,
        "area_km2": 100,
        "catchment_area_km2": 150
    }

def get_hazard_data(hazard_type: str, location_data: Dict) -> Dict[str, Any]:
    """Get hazard data (simulated)"""
    if hazard_type == "flood":
        return {
            "type": "flood",
            "subtype": "riverine_flood",
            "rainfall_mm": 180,
            "duration_hours": 24,
            "antecedent_condition": "normal",
            "expected_onset": datetime.utcnow().isoformat(),
            "uncertainty_hours": 12,
            "expected_duration": 48,
            "sources": ["IMD_forecast", "NASA_GPM"],
            "quality_score": 0.8,
            "recency_hours": 3
        }
    elif hazard_type == "earthquake":
        return {
            "type": "earthquake",
            "magnitude": 6.2,
            "depth_km": 15,
            "distance_km": 50,
            "expected_onset": datetime.utcnow().isoformat(),
            "uncertainty_hours": 1,  # Earthquakes have minimal warning
            "sources": ["IMD_seismic"],
            "quality_score": 0.9,
            "recency_hours": 0.1
        }
    else:
        # Default
        return {
            "type": hazard_type,
            "probability": 0.5,
            "expected_onset": datetime.utcnow().isoformat(),
            "uncertainty_hours": 24,
            "sources": ["simulated"],
            "quality_score": 0.5
        }

if __name__ == "__main__":
    main()