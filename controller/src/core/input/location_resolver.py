"""
Simple location resolver for testing.
Transforms raw location input into standardized GeoContext.
"""

import re
from typing import Dict, Any, Optional, Tuple, List
from dataclasses import asdict

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from shared.schemas.geo import GeoPoint, GeoRegion, GeoContext
from shared.schemas.user import UserContext
from shared.constants import SpatialResolution
from shared.errors import LocationResolutionError, ValidationError


class LocationResolver:
    """
    Simple location resolver for testing.
    Hardcoded place names - just to make it work.
    """
    
    # Simple hardcoded mappings for testing
    PLACE_TO_COORDINATES = {
        "new york city": (40.7128, -74.0060),
        "new york": (40.7128, -74.0060),
        "nyc": (40.7128, -74.0060),
        
        "los angeles": (34.0522, -118.2437),
        "la": (34.0522, -118.2437),
        
        "london": (51.5074, -0.1278),
        "tokyo": (35.6762, 139.6503),
        "paris": (48.8566, 2.3522),
        "berlin": (52.5200, 13.4050),
        "sydney": (-33.8688, 151.2093),
        "mumbai": (19.0760, 72.8777),
        
        # Test locations
        "test": (0.0, 0.0),
        "test_location": (0.0, 0.0),
        "unknown": (0.0, 0.0),  # Handle "unknown" gracefully
    }
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for parsing."""
        self.coord_pattern = re.compile(
            r'^\s*(-?\d+\.?\d*)\s*[,;\s]\s*(-?\d+\.?\d*)\s*$'
        )
        self.region_id_pattern = re.compile(r'^[a-z][a-z0-9_]*$')
    
    def resolve(self, 
                location_input: Any,
                user_context: Optional[UserContext] = None,
                resolution: Optional[SpatialResolution] = None) -> GeoContext:
        """
        Resolve any location input to GeoContext.
        Simple and reliable for testing.
        """
        if location_input is None:
            raise LocationResolutionError("Location input cannot be None")
        
        # If already a GeoContext, return it
        if isinstance(location_input, GeoContext):
            return location_input
        
        # Determine resolution
        if resolution is None and user_context:
            resolution = self._suggest_resolution(user_context)
        resolution = resolution or SpatialResolution.LOCAL
        
        try:
            # Handle different input types
            if isinstance(location_input, (str, int, float)):
                geo_context = self._resolve_from_string(str(location_input), resolution)
            elif isinstance(location_input, (tuple, list)):
                geo_context = self._resolve_from_sequence(location_input, resolution)
            elif isinstance(location_input, dict):
                geo_context = self._resolve_from_dict(location_input, resolution)
            elif isinstance(location_input, GeoPoint):
                geo_context = self._resolve_from_geopoint(location_input, resolution)
            elif isinstance(location_input, GeoRegion):
                geo_context = self._resolve_from_georegion(location_input, resolution)
            else:
                raise LocationResolutionError(
                    f"Unsupported location input type: {type(location_input)}"
                )
            
            return geo_context
            
        except Exception as e:
            if isinstance(e, (LocationResolutionError, ValidationError)):
                raise
            
            # For testing: create a generic location for any string
            if isinstance(location_input, str):
                return self._create_generic_location(location_input, resolution)
            
            raise LocationResolutionError(
                f"Failed to resolve location: {str(e)}"
            ) from e
    
    def _resolve_from_string(self, input_str: str, 
                           resolution: SpatialResolution) -> GeoContext:
        """Resolve location from string input."""
        input_str = input_str.strip()
        input_lower = input_str.lower()
        
        # Try coordinates first
        coord_match = self.coord_pattern.match(input_str)
        if coord_match:
            lat = float(coord_match.group(1))
            lon = float(coord_match.group(2))
            return self._create_point_context(lat, lon, resolution, "coordinates")
        
        # Try hardcoded place names
        if input_lower in self.PLACE_TO_COORDINATES:
            lat, lon = self.PLACE_TO_COORDINATES[input_lower]
            return self._create_point_context(lat, lon, resolution, "hardcoded")
        
        # Try if it looks like a region ID
        if self.region_id_pattern.match(input_lower.replace(' ', '_')):
            region_id = input_lower.replace(' ', '_')
            return self._create_region_context(region_id, resolution, input_str)
        
        # Fallback: create a generic location
        return self._create_generic_location(input_str, resolution)
    
    def _resolve_from_sequence(self, sequence, 
                              resolution: SpatialResolution) -> GeoContext:
        """Resolve location from list/tuple."""
        if len(sequence) == 2:
            # Try to convert to floats
            try:
                lat = float(sequence[0])
                lon = float(sequence[1])
                return self._create_point_context(lat, lon, resolution, "list")
            except (ValueError, TypeError):
                raise ValidationError(
                    f"Could not convert sequence elements to coordinates: {sequence}"
                )
        elif len(sequence) == 4:
            # Assume bounding box
            try:
                bbox = [float(x) for x in sequence]
                return self._create_bbox_context(bbox, resolution)
            except (ValueError, TypeError):
                raise ValidationError(
                    f"Could not convert bounding box elements to floats: {sequence}"
                )
        else:
            raise ValidationError(
                f"Sequence must have 2 (lat,lon) or 4 (bbox) elements, got {len(sequence)}"
            )
    
    def _resolve_from_dict(self, input_dict: Dict, 
                          resolution: SpatialResolution) -> GeoContext:
        """Resolve location from dictionary."""
        # Try coordinates
        if 'lat' in input_dict and 'lon' in input_dict:
            try:
                lat = float(input_dict['lat'])
                lon = float(input_dict['lon'])
                return self._create_point_context(lat, lon, resolution, "dict")
            except (ValueError, TypeError):
                raise ValidationError(
                    f"Could not convert lat/lon to floats: {input_dict['lat']}, {input_dict['lon']}"
                )
        
        # Try region ID
        if 'region_id' in input_dict:
            region_id = str(input_dict['region_id'])
            name = input_dict.get('name', region_id)
            return self._create_region_context(region_id, resolution, name)
        
        # Try coordinates as list
        if 'coordinates' in input_dict:
            coords = input_dict['coordinates']
            if isinstance(coords, (list, tuple)) and len(coords) == 2:
                try:
                    lat = float(coords[0])
                    lon = float(coords[1])
                    return self._create_point_context(lat, lon, resolution, "dict_coords")
                except (ValueError, TypeError):
                    raise ValidationError(
                        f"Could not convert coordinates to floats: {coords}"
                    )
        
        raise ValidationError(
            "Dictionary must contain 'lat'/'lon', 'region_id', or 'coordinates'"
        )
    
    def _resolve_from_geopoint(self, point: GeoPoint,
                              resolution: SpatialResolution) -> GeoContext:
        """Create GeoContext from GeoPoint."""
        return self._create_point_context(point.lat, point.lon, resolution, "geopoint")
    
    def _resolve_from_georegion(self, region: GeoRegion,
                               resolution: SpatialResolution) -> GeoContext:
        """Create GeoContext from GeoRegion."""
        # If region has no spatial representation, add a default center point
        if region.center_point is None and region.bounding_box is None and region.polygon_wkt is None:
            # Create a default center at (0,0) for testing
            region = GeoRegion(
                region_id=region.region_id,
                name=region.name,
                resolution=region.resolution,
                center_point=GeoPoint(lat=0.0, lon=0.0),
                buffer_radius_km=10.0
            )
        
        return GeoContext(
            primary_region=region,
            adjacent_regions=[],
            resolution=resolution or region.resolution
        )
    
    def _create_point_context(self, lat: float, lon: float,
                             resolution: SpatialResolution,
                             source: str) -> GeoContext:
        """Create GeoContext from coordinates."""
        # Validate coordinates
        if not (-90 <= lat <= 90):
            raise ValidationError(f"Latitude {lat} out of range [-90, 90]")
        if not (-180 <= lon <= 180):
            raise ValidationError(f"Longitude {lon} out of range [-180, 180]")
        
        point = GeoPoint(lat=lat, lon=lon)
        
        # Determine buffer based on resolution
        if resolution == SpatialResolution.LOCAL:
            buffer_km = 5.0
        elif resolution == SpatialResolution.REGIONAL:
            buffer_km = 50.0
        elif resolution == SpatialResolution.NATIONAL:
            buffer_km = 500.0
        else:
            buffer_km = None
        
        # Create a simple region ID
        region_id = f"loc_{abs(lat):.2f}_{abs(lon):.2f}"
        
        region = GeoRegion(
            region_id=region_id,
            name=f"Location at {lat:.4f}, {lon:.4f}",
            resolution=resolution,
            center_point=point,
            buffer_radius_km=buffer_km
        )
        
        return GeoContext(
            primary_region=region,
            adjacent_regions=[],
            resolution=resolution,
            metadata={
                "source": source,
                "resolved": True,
                "has_coordinates": True
            }
        )
    
    def _create_region_context(self, region_id: str,
                              resolution: SpatialResolution,
                              name: Optional[str] = None) -> GeoContext:
        """Create GeoContext from region ID."""
        name = name or region_id.replace('_', ' ').title()
        
        # For testing: create a default point for any region
        # In production, this would come from a database
        point = GeoPoint(lat=0.0, lon=0.0)
        
        region = GeoRegion(
            region_id=region_id,
            name=name,
            resolution=resolution,
            center_point=point,
            buffer_radius_km=10.0
        )
        
        return GeoContext(
            primary_region=region,
            adjacent_regions=[],
            resolution=resolution,
            metadata={
                "source": "region_id",
                "resolved": True,
                "has_coordinates": True,
                "note": "Using default coordinates for testing"
            }
        )
    
    def _create_generic_location(self, location_str: str,
                                resolution: SpatialResolution) -> GeoContext:
        """
        Create a generic location when we can't resolve properly.
        This ensures the resolver never fails for testing.
        """
        # Create a safe region ID
        safe_id = re.sub(r'[^a-z0-9]', '_', location_str.lower())
        if not safe_id:
            safe_id = "unknown"
        safe_id = safe_id[:30]  # Limit length
        
        # Use default coordinates for testing
        point = GeoPoint(lat=0.0, lon=0.0)
        
        region = GeoRegion(
            region_id=f"gen_{safe_id}",
            name=f"Area: {location_str[:50]}",
            resolution=resolution,
            center_point=point,
            buffer_radius_km=10.0
        )
        
        return GeoContext(
            primary_region=region,
            adjacent_regions=[],
            resolution=resolution,
            metadata={
                "source": "generic_fallback",
                "resolved": False,
                "has_coordinates": False,
                "original_input": location_str,
                "note": "Created generic location for testing"
            }
        )
    
    def _create_bbox_context(self, bbox: List[float],
                            resolution: SpatialResolution) -> GeoContext:
        """Create GeoContext from bounding box."""
        if len(bbox) != 4:
            raise ValidationError(f"Bounding box must have 4 elements, got {len(bbox)}")
        
        min_lon, min_lat, max_lon, max_lat = bbox
        
        # Validate
        if not (-90 <= min_lat <= 90) or not (-90 <= max_lat <= 90):
            raise ValidationError(f"Latitudes out of range: {min_lat}, {max_lat}")
        if not (-180 <= min_lon <= 180) or not (-180 <= max_lon <= 180):
            raise ValidationError(f"Longitudes out of range: {min_lon}, {max_lon}")
        if min_lat > max_lat:
            raise ValidationError(f"min_lat ({min_lat}) > max_lat ({max_lat})")
        if min_lon > max_lon:
            raise ValidationError(f"min_lon ({min_lon}) > max_lon ({max_lon})")
        
        # Calculate center
        center_lat = (min_lat + max_lat) / 2
        center_lon = (min_lon + max_lon) / 2
        
        region = GeoRegion(
            region_id=f"bbox_{center_lat:.2f}_{center_lon:.2f}",
            name=f"Bounding box area",
            resolution=resolution,
            bounding_box=bbox
        )
        
        return GeoContext(
            primary_region=region,
            adjacent_regions=[],
            resolution=resolution,
            metadata={
                "source": "bounding_box",
                "resolved": True,
                "has_coordinates": True
            }
        )
    
    def _suggest_resolution(self, user_context: UserContext) -> SpatialResolution:
        """Suggest spatial resolution based on user role."""
        if user_context.role.value in ['citizen', 'researcher']:
            return SpatialResolution.LOCAL
        elif user_context.role.value in ['local_authority', 'ngo']:
            return SpatialResolution.REGIONAL
        else:  # state_authority, federal_authority, system_admin
            return SpatialResolution.NATIONAL