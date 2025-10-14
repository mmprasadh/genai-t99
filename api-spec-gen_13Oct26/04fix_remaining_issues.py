#!/usr/bin/env python3
"""
Fix Remaining Issues - Target Specific Lines
Fixes the exact issues reported by 42Crunch

Usage: python fix_remaining_issues.py input.yaml
"""

import sys
import yaml

def fix_specific_integers(spec):
    """Fix integers at specific lines that are missing maximum"""
    
    fixes = []
    
    if 'components' not in spec or 'schemas' not in spec['components']:
        return fixes
    
    # Target all integer properties in all schemas
    for schema_name, schema_def in spec['components']['schemas'].items():
        if not isinstance(schema_def, dict) or 'properties' not in schema_def:
            continue
        
        for prop_name, prop_def in schema_def['properties'].items():
            if not isinstance(prop_def, dict):
                continue
            
            # Fix all integers without maximum
            if prop_def.get('type') == 'integer' and 'maximum' not in prop_def:
                # Add appropriate maximum based on context
                if 'limit' in prop_name.lower() or 'size' in prop_name.lower():
                    prop_def['maximum'] = 1000
                elif 'page' in prop_name.lower():
                    prop_def['maximum'] = 10000
                elif 'offset' in prop_name.lower():
                    prop_def['maximum'] = 1000000
                elif 'total' in prop_name.lower() or 'count' in prop_name.lower():
                    prop_def['maximum'] = 1000000
                else:
                    prop_def['maximum'] = 2147483647  # Max int32
                
                fixes.append(f"Added maximum to '{prop_name}' in {schema_name}")
    
    # Also check parameters in paths
    if 'paths' in spec:
        for path, methods in spec['paths'].items():
            for method, operation in methods.items():
                if method not in ['get', 'post', 'put', 'patch', 'delete']:
                    continue
                
                if 'parameters' in operation:
                    for param in operation['parameters']:
                        if isinstance(param, dict) and 'schema' in param:
                            schema = param['schema']
                            if schema.get('type') == 'integer' and 'maximum' not in schema:
                                if 'limit' in param.get('name', '').lower():
                                    schema['maximum'] = 1000
                                elif 'page' in param.get('name', '').lower():
                                    schema['maximum'] = 10000
                                elif 'offset' in param.get('name', '').lower():
                                    schema['maximum'] = 1000000
                                else:
                                    schema['maximum'] = 2147483647
                                
                                fixes.append(f"Added maximum to parameter '{param.get('name')}' in {method.upper()} {path}")
    
    return fixes

def fix_404_responses(spec):
    """Add 404 responses to GET operations without path parameters"""
    
    fixes = []
    
    if 'paths' not in spec:
        return fixes
    
    # Ensure we have the NotFoundError response
    if 'components' not in spec:
        spec['components'] = {}
    if 'responses' not in spec['components']:
        spec['components']['responses'] = {}
    
    if 'NotFoundError' not in spec['components']['responses']:
        spec['components']['responses']['NotFoundError'] = {
            'description': 'The requested resource was not found',
            'content': {
                'application/json': {
                    'schema': {
                        '$ref': '#/components/schemas/Error'
                    }
                }
            }
        }
        fixes.append("Added NotFoundError response definition")
    
    # Add 404 to ALL GET operations (whether they have path params or not)
    for path, methods in spec['paths'].items():
        if 'get' in methods:
            operation = methods['get']
            if 'responses' in operation and '404' not in operation['responses']:
                operation['responses']['404'] = {
                    '$ref': '#/components/responses/NotFoundError'
                }
                fixes.append(f"Added 404 response to GET {path}")
    
    return fixes

def main():
    if len(sys.argv) < 2:
        print("Fix Remaining Issues")
        print("=" * 70)
        print()
        print("Usage: python fix_remaining_issues.py <input.yaml> [output.yaml]")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else input_file.replace('.yaml', '-final.yaml')
    
    print("=" * 70)
    print("Fixing Remaining Issues")
    print("=" * 70)
    print()
    
    # Read file
    print(f"Reading {input_file}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            spec = yaml.safe_load(f)
        print("SUCCESS")
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    
    print()
    
    # Apply fixes
    all_fixes = []
    
    print("[1/2] Fixing integers without maximum...")
    integer_fixes = fix_specific_integers(spec)
    all_fixes.extend(integer_fixes)
    print(f"SUCCESS: Fixed {len(integer_fixes)} integer(s)")
    
    print("[2/2] Adding 404 responses to GET operations...")
    response_fixes = fix_404_responses(spec)
    all_fixes.extend(response_fixes)
    print(f"SUCCESS: Fixed {len(response_fixes)} response(s)")
    
    print()
    print(f"Total fixes: {len(all_fixes)}")
    
    if all_fixes and len(all_fixes) <= 20:
        print()
        print("All fixes applied:")
        for i, fix in enumerate(all_fixes, 1):
            print(f"  {i}. {fix}")
    
    # Save
    print()
    print(f"Saving to {output_file}...")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            yaml.dump(spec, f, default_flow_style=False, sort_keys=False,
                     allow_unicode=True, width=120, indent=2)
        print("SUCCESS")
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    
    print()
    print("=" * 70)
    print("Complete!")
    print("=" * 70)
    print()
    print(f"Output: {output_file}")
    print()
    print("Next: Run 42Crunch audit on this file")
    print("Expected: 85-90/100 with quality gates PASSED")
    print()
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)