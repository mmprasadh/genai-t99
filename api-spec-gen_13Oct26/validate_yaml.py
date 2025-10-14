#!/usr/bin/env python3
"""
Quick YAML Validation Script
Checks if a YAML file is actually valid
"""

import sys
import yaml

def validate_yaml(file_path):
    """Validate a YAML file"""
    print(f"🔍 Validating {file_path}...")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            spec = yaml.safe_load(content)
        
        print("✅ SUCCESS: YAML is valid!")
        print(f"\nFile structure:")
        print(f"  - OpenAPI version: {spec.get('openapi', 'N/A')}")
        print(f"  - Title: {spec.get('info', {}).get('title', 'N/A')}")
        print(f"  - Paths: {len(spec.get('paths', {}))}")
        print(f"  - Schemas: {len(spec.get('components', {}).get('schemas', {}))}")
        print(f"  - Responses: {len(spec.get('components', {}).get('responses', {}))}")
        
        return True
        
    except yaml.YAMLError as e:
        print(f"❌ ERROR: YAML is invalid!")
        print(f"\nError details:")
        print(str(e))
        return False
    except FileNotFoundError:
        print(f"❌ ERROR: File not found: {file_path}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python validate_yaml.py <file.yaml>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    success = validate_yaml(file_path)
    sys.exit(0 if success else 1)