# branches/branch1_risk_assessment/spatiotemporal_models/hazard_models/flood/riverine_flood.py

class RiverineFloodModel:
    """
    Simplified riverine flood model
    Uses rating curves and channel capacity
    """
    
    def __init__(self, river_data: Dict):
        self.river_data = river_data
        self.rating_curve = self._build_rating_curve()
    
    def _build_rating_curve(self) -> Dict[float, float]:
        """Build discharge-water level relationship"""
        # Simplified rating curve Q = a * H^b
        # In reality, this would come from gauge data
        return {
            100: 2.5,   # 100 m3/s → 2.5m water level
            500: 4.0,   # 500 m3/s → 4.0m
            1000: 5.5,  # 1000 m3/s → 5.5m
            2000: 7.0,  # 2000 m3/s → 7.0m
            5000: 9.5   # 5000 m3/s → 9.5m
        }
    
    def estimate_inundation(self, 
                           discharge_m3s: float,
                           river_section: str = "middle") -> Dict[str, Any]:
        """
        Estimate inundation extent from discharge
        
        Args:
            discharge_m3s: River discharge
            river_section: "upper", "middle", "lower"
            
        Returns:
            Inundation characteristics
        """
        
        # Get water level from rating curve
        water_level = self._interpolate_rating_curve(discharge_m3s)
        
        # Adjust for river section
        section_multiplier = {
            "upper": 1.2,  # Steeper gradient
            "middle": 1.0,
            "lower": 0.8   # Flatter gradient
        }
        
        adjusted_level = water_level * section_multiplier.get(river_section, 1.0)
        
        # Check against flood levels
        bankfull_level = 3.0  # meters
        danger_level = 4.5    # meters
        highest_flood_level = 6.0  # meters (historical max)
        
        # Determine flood status
        if adjusted_level < bankfull_level:
            status = "normal"
            overflow = False
        elif adjusted_level < danger_level:
            status = "warning"
            overflow = adjusted_level - bankfull_level
        else:
            status = "danger"
            overflow = adjusted_level - bankfull_level
        
        # Estimate inundation area (simplified)
        if overflow > 0:
            # Rough estimate: 1km2 per 0.5m overflow for 10km river length
            inundation_area_km2 = overflow * 20  # Simplified relationship
        else:
            inundation_area_km2 = 0
        
        return {
            "water_level_m": adjusted_level,
            "overflow_m": max(0, overflow),
            "status": status,
            "inundation_area_km2": inundation_area_km2,
            "discharge_m3s": discharge_m3s,
            "bankfull_exceedance": adjusted_level - bankfull_level
        }
    
    def _interpolate_rating_curve(self, discharge: float) -> float:
        """Interpolate water level from discharge"""
        sorted_levels = sorted(self.rating_curve.items())
        
        if discharge <= sorted_levels[0][0]:
            return sorted_levels[0][1]
        elif discharge >= sorted_levels[-1][0]:
            return sorted_levels[-1][1]
        
        for i in range(len(sorted_levels) - 1):
            q1, h1 = sorted_levels[i]
            q2, h2 = sorted_levels[i + 1]
            
            if q1 <= discharge <= q2:
                # Linear interpolation
                fraction = (discharge - q1) / (q2 - q1)
                return h1 + fraction * (h2 - h1)
        
        return sorted_levels[-1][1]  # Fallback