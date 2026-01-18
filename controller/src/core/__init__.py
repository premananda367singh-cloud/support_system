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

# For shared imports, we need to handle the path
import sys
import os

# Calculate the project root (3 levels up from this file)
current_file = os.path.abspath(__file__)
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from shared.schemas.contracts import BranchInput
    from shared.schemas.geo import GeoContext
    from shared.schemas.user import UserContext
    from shared.constants import HazardType, TimeWindow, BranchType
    from shared.errors import DisasterPreparednessError, ValidationError
except ImportError as e:
    print(f"Import error: {e}")
    print(f"Python path: {sys.path}")
    print(f"Looking for shared in: {project_root}")
    raise

# ... rest of the controller code remains the same ...