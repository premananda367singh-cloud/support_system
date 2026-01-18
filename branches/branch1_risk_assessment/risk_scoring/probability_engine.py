# branches/branch1_risk_assessment/risk_scoring/probability_engine.py

import yaml
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime, timedelta
import logging

from ..output_schema.risk_signal import RiskSignal, HazardType, RiskLevel

logger = logging.getLogger(__name__)

class RiskProbabilityEngine:
    """
    Main engine for calculating risk probability
    Combines hazard, exposure, and vulnerability
    """
    
    def __init__(self, config_path: str = None):
        self.config = self._load_config(config_path)
        self.models = self._initialize_models()
        logger.info("RiskProbabilityEngine initialized")
    
    def calculate_risk(self, 
                      location_data: Dict[str, Any],
                      hazard_data: Dict[str, Any],
                      exposure_data: Dict[str, Any] = None,
                      vulnerability_data: Dict[str, Any] = None) -> RiskSignal:
        """
        Main method to calculate risk
        
        Args:
            location_data: Geographic information
            hazard_data: Hazard characteristics
            exposure_data: Population and assets exposed
            vulnerability_data: Vulnerability factors
            
        Returns:
            RiskSignal object
        """
        
        start_time = datetime.utcnow()
        
        # Step 1: Calculate hazard probability
        hazard_type = HazardType(hazard_data.get('type', 'flood'))
        hazard_prob, hazard_details = self._calculate_hazard_probability(
            hazard_type, hazard_data, location_data
        )
        
        # Step 2: Calculate exposure (if not provided)
        if exposure_data is None:
            exposure_data = self._estimate_exposure(location_data, hazard_details)
        
        exposure_score = self._calculate_exposure_score(exposure_data)
        
        # Step 3: Calculate vulnerability (if not provided)
        if vulnerability_data is None:
            vulnerability_data = self._estimate_vulnerability(location_data)
        
        vulnerability_score = self._calculate_vulnerability_score(vulnerability_data)
        
        # Step 4: Combine using risk equation: Risk = H × E × V
        risk_score = hazard_prob * exposure_score * vulnerability_score
        
        # Step 5: Calculate confidence
        confidence = self._calculate_confidence(
            hazard_data=hazard_data,
            exposure_data=exposure_data,
            vulnerability_data=vulnerability_data,
            location_data=location_data
        )
        
        # Step 6: Adjust for regional factors
        region_adjustment = self._get_region_adjustment(location_data, hazard_type)
        adjusted_risk_score = min(1.0, risk_score * region_adjustment)
        
        # Step 7: Build RiskSignal
        processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        risk_signal = RiskSignal(
            hazard_type=hazard_type,
            hazard_subtype=hazard_data.get('subtype'),
            
            # Spatial data
            affected_region=location_data.get('geojson', {}),
            centroid=location_data.get('centroid', (0, 0)),
            bounding_box=location_data.get('bbox', (0, 0, 0, 0)),
            
            # Temporal data
            onset_probabilities=self._calculate_onset_probabilities(hazard_data),
            expected_onset=hazard_data.get('expected_onset', 
                                         datetime.utcnow() + timedelta(hours=24)),
            onset_uncertainty_hours=hazard_data.get('uncertainty_hours', 12),
            expected_duration_hours=hazard_data.get('expected_duration', 48),
            
            # Risk quantification
            risk_score=adjusted_risk_score,
            risk_confidence=confidence,
            
            # Intensity metrics
            intensity_metrics=hazard_details.get('intensity_metrics', {}),
            
            # Exposure
            population_at_risk=exposure_data.get('population_at_risk', 0),
            population_density_per_km2=exposure_data.get('density_per_km2', 0),
            infrastructure_risk_score=exposure_data.get('infrastructure_risk', 0),
            
            # Vulnerability
            vulnerability_factors=vulnerability_data.get('factors', {}),
            overall_vulnerability=vulnerability_score,
            
            # Data quality
            data_sources=hazard_data.get('sources', []) + 
                        exposure_data.get('sources', []) + 
                        vulnerability_data.get('sources', []),
            data_quality_score=self._calculate_data_quality(
                hazard_data, exposure_data, vulnerability_data
            ),
            missing_critical_data=self._identify_missing_data(
                hazard_data, exposure_data, vulnerability_data
            ),
            
            # Warnings
            warnings=self._generate_warnings(
                hazard_data, exposure_data, vulnerability_data, confidence
            ),
            
            # Metadata
            processing_time_ms=processing_time,
            valid_until=datetime.utcnow() + timedelta(hours=24)
        )
        
        logger.info(f"Risk assessment complete: {risk_signal.risk_score:.3f} "
                   f"(confidence: {risk_signal.risk_confidence:.3f})")
        
        return risk_signal
    
    def _calculate_hazard_probability(self, 
                                     hazard_type: HazardType,
                                     hazard_data: Dict,
                                     location_data: Dict) -> Tuple[float, Dict]:
        """Calculate probability of hazardous event"""
        
        if hazard_type == HazardType.FLOOD:
            return self._flood_probability(hazard_data, location_data)
        elif hazard_type == HazardType.EARTHQUAKE:
            return self._earthquake_probability(hazard_data, location_data)
        elif hazard_type == HazardType.CYCLONE:
            return self._cyclone_probability(hazard_data, location_data)
        else:
            # Default fallback
            probability = hazard_data.get('probability', 0.5)
            return probability, {"intensity_metrics": {}}
    
    def _flood_probability(self, hazard_data: Dict, location_data: Dict) -> Tuple[float, Dict]:
        """Calculate flood probability"""
        
        rainfall_mm = hazard_data.get('rainfall_mm', 0)
        duration_hours = hazard_data.get('duration_hours', 24)
        antecedent = hazard_data.get('antecedent_condition', 'normal')
        
        # Use rainfall-runoff model
        from ..spatiotemporal_models.hazard_models.flood.rainfall_runoff import SimplifiedRainfallRunoffModel
        
        # Estimate catchment area from location
        catchment_area = location_data.get('catchment_area_km2', 100)
        
        model = SimplifiedRainfallRunoffModel(catchment_area)
        
        # Get flood peak estimate
        flood_estimate = model.estimate_flood_peak(
            rainfall_mm, duration_hours, antecedent
        )
        
        # Calculate probability based on rainfall intensity
        # Simplified: logistic function of rainfall intensity
        intensity_mmh = rainfall_mm / max(1, duration_hours)
        
        # Get thresholds from config
        warning_threshold = self.config['hazards']['flood']['thresholds']['warning']['rainfall_intensity_mmh']
        severe_threshold = self.config['hazards']['flood']['thresholds']['severe']['rainfall_intensity_mmh']
        
        # Logistic probability
        k = 0.3  # Steepness
        x0 = (warning_threshold + severe_threshold) / 2
        
        probability = 1 / (1 + np.exp(-k * (intensity_mmh - x0)))
        
        # Adjust based on duration
        duration_factor = min(1.0, duration_hours / 24)
        probability *= duration_factor
        
        # Cap probability
        probability = min(0.95, probability)
        
        intensity_metrics = {
            "expected_depth_m": flood_estimate['peak_discharge_m3s'] / 100,  # Simplified
            "peak_discharge_m3s": flood_estimate['peak_discharge_m3s'],
            "flood_volume_m3": flood_estimate['flood_volume_m3'],
            "rainfall_mm": rainfall_mm,
            "duration_hours": duration_hours
        }
        
        return probability, {"intensity_metrics": intensity_metrics}
    
    def _earthquake_probability(self, hazard_data: Dict, location_data: Dict) -> Tuple[float, Dict]:
        """Calculate earthquake probability"""
        
        magnitude = hazard_data.get('magnitude', 5.0)
        depth_km = hazard_data.get('depth_km', 10)
        
        # Get seismic zone from location
        seismic_zone = location_data.get('seismic_zone', 'III')
        zone_factors = {'II': 0.3, 'III': 0.5, 'IV': 0.7, 'V': 0.9}
        zone_factor = zone_factors.get(seismic_zone, 0.5)
        
        # Probability based on magnitude and zone
        # Simplified: higher magnitude in higher zones = higher probability
        magnitude_factor = (magnitude - 4.0) / 6.0  # Normalize 4.0-10.0 to 0-1
        probability = zone_factor * magnitude_factor
        
        # Adjust for depth (shallower = more damaging)
        depth_factor = max(0.1, 1.0 - (depth_km / 100))
        probability *= depth_factor
        
        # Calculate PGA (Peak Ground Acceleration)
        distance_km = hazard_data.get('distance_km', 50)
        pga_g = self._estimate_pga(magnitude, distance_km, seismic_zone)
        
        intensity_metrics = {
            "magnitude": magnitude,
            "depth_km": depth_km,
            "pga_g": pga_g,
            "seismic_zone": seismic_zone,
            "expected_mmi": self._estimate_mmi(pga_g)
        }
        
        return probability, {"intensity_metrics": intensity_metrics}
    
    def _estimate_pga(self, magnitude: float, distance_km: float, zone: str) -> float:
        """Simplified PGA estimation"""
        # Very simplified attenuation
        pga = 0.1 * (10 ** (0.5 * magnitude)) / (distance_km + 10)
        
        # Zone multiplier
        zone_multiplier = {'II': 0.5, 'III': 0.8, 'IV': 1.2, 'V': 1.5}
        pga *= zone_multiplier.get(zone, 1.0)
        
        return min(1.0, pga)  # Cap at 1g
    
    def _estimate_mmi(self, pga_g: float) -> str:
        """Convert PGA to Modified Mercalli Intensity"""
        if pga_g < 0.017: return "I"
        elif pga_g < 0.06: return "II-III"
        elif pga_g < 0.12: return "IV"
        elif pga_g < 0.22: return "V"
        elif pga_g < 0.40: return "VI"
        elif pga_g < 0.75: return "VII"
        elif pga_g < 1.39: return "VIII"
        elif pga_g < 2.68: return "IX"
        else: return "X+"
    
    def _calculate_exposure_score(self, exposure_data: Dict) -> float:
        """Calculate exposure score (0-1)"""
        
        population = exposure_data.get('population_at_risk', 0)
        density = exposure_data.get('density_per_km2', 0)
        infrastructure = exposure_data.get('critical_infrastructure_count', 0)
        
        # Normalize each component
        pop_score = min(1.0, population / 100000)  # 100k max
        density_score = min(1.0, density / 10000)  # 10k/km2 max
        infra_score = min(1.0, infrastructure / 50)  # 50 facilities max
        
        # Weighted average
        weights = {'population': 0.4, 'density': 0.3, 'infrastructure': 0.3}
        score = (
            weights['population'] * pop_score +
            weights['density'] * density_score +
            weights['infrastructure'] * infra_score
        )
        
        return min(1.0, score)
    
    def _calculate_vulnerability_score(self, vulnerability_data: Dict) -> float:
        """Calculate vulnerability score (0-1)"""
        
        factors = vulnerability_data.get('factors', {})
        
        # Extract relevant factors
        poverty_rate = factors.get('poverty_rate', 0.2)
        literacy_rate = factors.get('literacy_rate', 0.7)
        housing_quality = factors.get('housing_quality', 0.5)  # 0=poor, 1=good
        access_services = factors.get('access_services', 0.5)  # 0=poor, 1=good
        
        # Convert to vulnerability (inverse of positive factors)
        poverty_vuln = poverty_rate
        literacy_vuln = 1.0 - literacy_rate
        housing_vuln = 1.0 - housing_quality
        services_vuln = 1.0 - access_services
        
        # Weighted average
        weights = {
            'poverty': 0.3,
            'literacy': 0.2,
            'housing': 0.3,
            'services': 0.2
        }
        
        score = (
            weights['poverty'] * poverty_vuln +
            weights['literacy'] * literacy_vuln +
            weights['housing'] * housing_vuln +
            weights['services'] * services_vuln
        )
        
        return min(1.0, score)
    
    def _calculate_confidence(self, **data_dicts) -> float:
        """Calculate overall confidence score"""
        
        confidence_scores = []
        weights = []
        
        for name, data in data_dicts.items():
            if data:
                # Each data source contributes to confidence
                quality = data.get('quality_score', 0.5)
                recency = data.get('recency_hours', 24)
                
                # Time decay: newer data = higher confidence
                time_score = max(0, 1 - (recency / 168))  # 1 week window
                
                source_confidence = (quality + time_score) / 2
                confidence_scores.append(source_confidence)
                weights.append(1.0)
        
        if not confidence_scores:
            return 0.5  # Default
        
        # Weighted average
        total_weight = sum(weights)
        weighted_sum = sum(c * w for c, w in zip(confidence_scores, weights))
        
        confidence = weighted_sum / total_weight
        
        # Apply minimum confidence based on risk
        # High risk assessments should have reasonable confidence
        if 'hazard_data' in data_dicts:
            hazard_prob = data_dicts['hazard_data'].get('probability', 0.5)
            if hazard_prob > 0.7 and confidence < 0.4:
                confidence = max(confidence, 0.5)
        
        return min(0.95, max(0.1, confidence))  # Bound between 0.1 and 0.95
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        if config_path is None:
            config_path = "../config/hazards_config.yaml"
        
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.warning(f"Failed to load config from {config_path}: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Return default configuration if file not found"""
        return {
            "hazards": {
                "flood": {
                    "thresholds": {
                        "warning": {"rainfall_intensity_mmh": 20},
                        "severe": {"rainfall_intensity_mmh": 40}
                    }
                }
            }
        }
    
    # Other helper methods would follow...