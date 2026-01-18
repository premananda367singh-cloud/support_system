# branches/branch1_risk_assessment/spatiotemporal_models/hazard_models/flood/rainfall_runoff.py

import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class SimplifiedRainfallRunoffModel:
    """
    Simplified rainfall-runoff model for flood risk assessment
    Based on GR4J conceptual model
    """
    
    def __init__(self, catchment_area_km2: float):
        """
        Args:
            catchment_area_km2: Catchment area in square kilometers
        """
        self.catchment_area = catchment_area_km2
        
        # Model parameters (calibrated for Indian conditions)
        self.params = {
            'storage_capacity': 150,  # mm, maximum soil storage
            'baseflow_coef': 0.2,     # Baseflow coefficient
            'runoff_coef': 0.6,       # Direct runoff coefficient
            'routing_time': 6,        # hours, time of concentration
        }
    
    def calculate_runoff(self, 
                        rainfall_series: List[float],
                        antecedent_condition: str = "normal") -> Dict[str, List[float]]:
        """
        Calculate runoff from rainfall series
        
        Args:
            rainfall_series: Rainfall in mm for each time step
            antecedent_condition: "dry", "normal", "wet"
            
        Returns:
            Dictionary with runoff components
        """
        
        # Adjust parameters based on antecedent condition
        adjusted_params = self._adjust_params(antecedent_condition)
        
        # Initialize storage
        soil_storage = adjusted_params['initial_storage']  # mm
        runoff = []
        baseflow = []
        total_streamflow = []
        
        for rainfall_mm in rainfall_series:
            # Calculate infiltration
            infiltration = min(rainfall_mm, 
                             adjusted_params['infiltration_capacity'])
            
            # Update soil storage
            soil_storage += infiltration
            if soil_storage > adjusted_params['storage_capacity']:
                surface_runoff = soil_storage - adjusted_params['storage_capacity']
                soil_storage = adjusted_params['storage_capacity']
            else:
                surface_runoff = 0
            
            # Calculate direct runoff from excess rainfall
            excess_rainfall = rainfall_mm - infiltration
            direct_runoff = excess_rainfall * adjusted_params['runoff_coef']
            
            # Calculate baseflow
            current_baseflow = soil_storage * adjusted_params['baseflow_coef']
            
            # Total runoff for this time step
            total_runoff_mm = surface_runoff + direct_runoff + current_baseflow
            
            # Convert mm to m3/s
            area_m2 = self.catchment_area * 1e6
            runoff_m3s = (total_runoff_mm / 1000) * area_m2 / 3600  # Assuming hourly data
            
            runoff.append(direct_runoff)
            baseflow.append(current_baseflow)
            total_streamflow.append(runoff_m3s)
            
            # Update soil storage (subtract baseflow and some evaporation)
            soil_storage -= current_baseflow
            soil_storage *= 0.99  # Small evaporation loss
        
        return {
            'direct_runoff_mm': runoff,
            'baseflow_mm': baseflow,
            'streamflow_m3s': total_streamflow,
            'final_storage_mm': soil_storage
        }
    
    def _adjust_params(self, condition: str) -> Dict:
        """Adjust parameters based on antecedent conditions"""
        params = self.params.copy()
        
        if condition == "dry":
            params.update({
                'initial_storage': 50,  # mm
                'infiltration_capacity': 25,  # mm/hr
                'runoff_coef': 0.4
            })
        elif condition == "wet":
            params.update({
                'initial_storage': 120,  # mm
                'infiltration_capacity': 5,  # mm/hr
                'runoff_coef': 0.8
            })
        else:  # normal
            params.update({
                'initial_storage': 75,  # mm
                'infiltration_capacity': 15,  # mm/hr
                'runoff_coef': 0.6
            })
        
        return params
    
    def estimate_flood_peak(self, 
                           rainfall_mm: float,
                           duration_hours: float,
                           condition: str = "normal") -> Dict[str, float]:
        """
        Quick estimate of flood peak from rainfall event
        
        Args:
            rainfall_mm: Total rainfall in mm
            duration_hours: Duration of rainfall event
            condition: Antecedent condition
            
        Returns:
            Estimated peak discharge and timing
        """
        
        # Create synthetic rainfall series (triangular hyetograph)
        rainfall_intensity = rainfall_mm / duration_hours
        time_to_peak = duration_hours * 0.4  # Peak at 40% of duration
        
        # Generate rainfall series
        time_steps = int(duration_hours)
        rainfall_series = []
        
        for t in range(time_steps):
            if t <= time_to_peak:
                # Rising limb
                intensity = rainfall_intensity * (t / time_to_peak)
            else:
                # Falling limb
                intensity = rainfall_intensity * ((duration_hours - t) / 
                                                (duration_hours - time_to_peak))
            rainfall_series.append(intensity)
        
        # Calculate runoff
        runoff_result = self.calculate_runoff(rainfall_series, condition)
        
        # Find peak
        peak_discharge = max(runoff_result['streamflow_m3s'])
        peak_time = runoff_result['streamflow_m3s'].index(peak_discharge)
        
        return {
            'peak_discharge_m3s': peak_discharge,
            'peak_time_hours': peak_time,
            'total_runoff_mm': sum(runoff_result['direct_runoff_mm']),
            'flood_volume_m3': peak_discharge * 3600 * 2  # Approximate
        }