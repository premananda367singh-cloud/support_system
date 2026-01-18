"""
Geographic context schema definitions.
Represents resolved geographic context (not raw user input).
No GIS logic, coordinate transformations, or external dependencies.
"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from enum import StrEnum

from ..constants import SpatialResolution

@dataclass(frozen=True)
class GeoPoint:
    """
    Immutable geographic point representation.
    All coordinates are in WGS84 (EPSG:4326).
    """
    lat: float  # Latitude: -90 to 90
    lon: float  # Longitude: -180 to 180
    
    def __post_init__(self):
        """Validate coordinates on initialization."""
        if not (-90 <= self.lat <= 90):
            raise ValueError(f"Latitude {self.lat} out of valid range [-90, 90]")
        if not (-180 <= self.lon <= 180):
            raise ValueError(f"Longitude {self.lon} out of valid range [-180, 180]")

@dataclass(frozen=True)
class GeoRegion:
    """
    Immutable geographic region representation.
    Can be represented as buffer around point or polygon.
    """
    region_id: str  # Unique identifier for the region
    name: str  # Human-readable name
    resolution: SpatialResolution  # Spatial resolution level
    
    # Optional representations (at least one should be provided)
    center_point: Optional[GeoPoint] = None  # For point/buffer representation
    buffer_radius_km: Optional[float] = None  # Buffer around center point
    polygon_wkt: Optional[str] = None  # Well-Known Text polygon representation
    bounding_box: Optional[List[float]] = None  # [min_lon, min_lat, max_lon, max_lat]
    
    def __post_init__(self):
        """Validate region representation."""
        has_representation = (
            self.center_point is not None or 
            self.polygon_wkt is not None or 
            self.bounding_box is not None
        )
        if not has_representation:
            raise ValueError("GeoRegion must have at least one spatial representation")
        
        if self.center_point and self.buffer_radius_km:
            if self.buffer_radius_km <= 0:
                raise ValueError("Buffer radius must be positive")
        
        if self.bounding_box:
            if len(self.bounding_box) != 4:
                raise ValueError("Bounding box must have 4 elements [min_lon, min_lat, max_lon, max_lat]")

@dataclass(frozen=True)
class GeoContext:
    """
    Canonical location object passed to branches.
    Contains all resolved geographic context for assessments.
    """
    primary_region: GeoRegion  # Main region of interest
    adjacent_regions: List[GeoRegion]  # Neighboring regions for context
    resolution: SpatialResolution  # Requested spatial resolution
    
    # Metadata
    elevation_m: Optional[float] = None  # Mean elevation in meters
    population: Optional[int] = None  # Estimated population in region
    area_sqkm: Optional[float] = None  # Area in square kilometers
    
    # Additional context (for future extensibility)
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        """Initialize metadata as empty dict if None."""
        if self.metadata is None:
            # Use object.__setattr__ for frozen dataclass
            object.__setattr__(self, 'metadata', {})
