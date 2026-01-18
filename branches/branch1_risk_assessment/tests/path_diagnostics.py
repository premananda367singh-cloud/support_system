# branches/branch1_risk_assessment/tests/path_diagnostic.py
import sys
from pathlib import Path

print("="*60)
print("PATH DIAGNOSTIC")
print("="*60)

# Current test file location
test_file = Path(__file__).resolve()
print(f"Test file: {test_file}")

# Try different levels
for i in range(6):
    parent = test_file.parents[i] if i < len(test_file.parents) else None
    if parent:
        print(f"Level {i} up: {parent.name} ({parent})")
        
        # Check if this looks like project root
        contents = list(parent.iterdir())[:3]
        has_shared = any(item.name == 'shared' for item in contents)
        has_branches = any(item.name == 'branches' for item in contents)
        
        if has_shared:
            print(f"   ✓ Found 'shared/' directory - THIS IS PROJECT ROOT!")
            project_root = parent
            break

print(f"\nRecommended project_root: {project_root}")
print(f"Path from test: {test_file.relative_to(project_root)}")

# Test the import
print(f"\nTesting import with project_root: {project_root}")
sys.path.insert(0, str(project_root))

try:
    import shared
    print("✅ Successfully imported 'shared' package")
    
    # Try to import constants
    from shared import constants
    print("✅ Successfully imported 'shared.constants'")
    
    # List available enums
    print("\nAvailable enums in shared.constants:")
    for name in dir(constants):
        obj = getattr(constants, name)
        if hasattr(obj, '__members__'):
            print(f"  - {name}")
            
except ImportError as e:
    print(f"❌ Import failed: {e}")