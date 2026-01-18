# branches/branch1_risk_assessment/data_ingestion/static_resources/osm_loader.py

import os
import json
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime
import geopandas as gpd
from shapely.geometry import Polygon, shape
import logging
    
logger = logging.getLogger(__name__)

class OSMLoader:
    """
    Load static infrastructure data from OpenStreetMap
    """
    
    def __init__(self, cache_dir: str = "./cache/osm"):
        self.cache_dir = cache_dir
        self.overpass_url = "https://overpass-api.de/api/interpreter"
        os.makedirs(cache_dir, exist_ok=True)
    
    def get_region_infrastructure(self, 
                                 bbox: Tuple[float, float, float, float],
                                 infrastructure_types: List[str] = None) -> Dict[str, Any]:
        """
        Fetch OSM data for a bounding box
        
        Args:
            bbox: (min_lon, min_lat, max_lon, max_lat)
            infrastructure_types: Types to fetch (hospitals, schools, etc.)
            
        Returns:
            Dictionary with infrastructure data
        """
        
        if infrastructure_types is None:
            infrastructure_types = [
                "hospitals", "schools", "roads", "rivers", 
                "buildings", "power_lines", "bridges"
            ]
        
        # Build Overpass QL query
        query = self._build_query(bbox, infrastructure_types)
        
        # Try cache first
        cache_key = f"{bbox}_{'_'.join(infrastructure_types)}.json"
        cache_path = os.path.join(self.cache_dir, cache_key)
        
        if os.path.exists(cache_path):
            cache_age = datetime.now().timestamp() - os.path.getmtime(cache_path)
            if cache_age < 86400:  # 24 hours
                logger.info(f"Loading from cache: {cache_path}")
                with open(cache_path, 'r') as f:
                    return json.load(f)
        
        # Fetch from Overpass API
        try:
            response = requests.post(
                self.overpass_url,
                data={'data': query},
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            # Process and structure the data
            structured = self._structure_osm_data(data, infrastructure_types)
            
            # Cache the result
            with open(cache_path, 'w') as f:
                json.dump(structured, f, indent=2)
                
            return structured
            
        except Exception as e:
            logger.error(f"Failed to fetch OSM data: {e}")
            # Try to load from backup cache if available
            return self._load_backup_data(bbox, infrastructure_types)
    
    def _build_query(self, bbox: Tuple[float, float, float, float], 
                    infra_types: List[str]) -> str:
        """Build Overpass QL query"""
        bbox_str = f"{bbox[1]},{bbox[0]},{bbox[3]},{bbox[2]}"  # Convert to south,west,north,east
        
        # Define OSM tags for different infrastructure types
        tag_mapping = {
            "hospitals": ["amenity=hospital", "amenity=clinic"],
            "schools": ["amenity=school", "amenity=university"],
            "roads": ['highway~"motorway|trunk|primary|secondary|tertiary"'],
            "rivers": ["waterway=river", "waterway=stream"],
            "buildings": ["building"],
            "power_lines": ["power=line"],
            "bridges": ["bridge=yes"],
            "shelters": ["amenity=shelter", "emergency=shelter"],
            "fire_stations": ["amenity=fire_station"],
            "police_stations": ["amenity=police"]
        }
        
        queries = []
        for infra in infra_types:
            if infra in tag_mapping:
                for tag in tag_mapping[infra]:
                    queries.append(f'node[{tag}]({bbox_str});')
                    queries.append(f'way[{tag}]({bbox_str});')
                    queries.append(f'relation[{tag}]({bbox_str});')
        
        query = f"""
        [out:json][timeout:25];
        (
          {''.join(queries)}
        );
        out body;
        >;
        out skel qt;
        """
        
        return query
    
    def _structure_osm_data(self, raw_data: Dict, infra_types: List[str]) -> Dict[str, Any]:
        """Structure raw OSM data into organized format"""
        structured = {
            "metadata": {
                "timestamp": datetime.utcnow().isoformat(),
                "infrastructure_types": infra_types,
                "element_count": len(raw_data.get('elements', []))
            },
            "features": {}
        }
        
        for element in raw_data.get('elements', []):
            elem_type = element.get('type')
            tags = element.get('tags', {})
            
            # Classify by infrastructure type
            infra_type = self._classify_element(tags)
            if infra_type not in structured["features"]:
                structured["features"][infra_type] = []
            
            feature = {
                "id": element.get("id"),
                "type": elem_type,
                "tags": tags,
                "geometry": self._extract_geometry(element)
            }
            
            structured["features"][infra_type].append(feature)
        
        return structured
    
    def _classify_element(self, tags: Dict[str, str]) -> str:
        """Classify OSM element by its tags"""
        if tags.get('amenity') == 'hospital':
            return 'hospitals'
        elif tags.get('amenity') == 'school':
            return 'schools'
        elif tags.get('highway'):
            return 'roads'
        elif tags.get('waterway'):
            return 'rivers'
        elif tags.get('building'):
            return 'buildings'
        elif tags.get('power') == 'line':
            return 'power_lines'
        elif tags.get('bridge') == 'yes':
            return 'bridges'
        else:
            return 'other'
    
    def _extract_geometry(self, element: Dict) -> Optional[Dict]:
        """Extract geometry from OSM element"""
        if 'lat' in element and 'lon' in element:
            # Node
            return {
                "type": "Point",
                "coordinates": [element['lon'], element['lat']]
            }
        elif 'geometry' in element:
            # Way with geometry
            coords = [(p['lon'], p['lat']) for p in element['geometry']]
            if len(coords) == 1:
                return {"type": "Point", "coordinates": coords[0]}
            else:
                return {"type": "LineString", "coordinates": coords}
        
        return None
    
    def _load_backup_data(self, bbox, infra_types):
        """Load backup data if API fails"""
        # This could load from local backup files or return minimal data
        return {
            "metadata": {
                "timestamp": datetime.utcnow().isoformat(),
                "source": "backup",
                "warning": "Using backup data - may be outdated"
            },
            "features": {infra: [] for infra in infra_types}
        }