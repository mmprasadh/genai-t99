#!/usr/bin/env python3
"""
Fix Broken $ref References
Repairs missing component references in OpenAPI specs

Usage: python fix_refs.py input.yaml
"""

import sys
import yaml
import re

def find_all_refs(obj, refs=None):
    """Find all $ref references in the spec"""
    if refs is None:
        refs = set()
    
    if isinstance(obj, dict):
        if '$ref' in obj:
            refs.add(obj['$ref'])
        for value in obj.values():
            find_all_refs(value, refs)
    elif isinstance(obj, list):
        for item in obj:
            find_all_refs(item, refs)
    
    return refs

def extract_ref_parts(ref):
    """Extract component type and name from $ref"""
    # Format: #/components/schemas/Error or #/components/responses/NotFound
    match = re.match(r'#/components/(\w+)/(\w+)', ref)
    if match:
        return match.group(1), match.group(2)
    return None, None

def create_missing_components(spec, missing_refs):
    """Create missing component definitions"""
    
    if 'components' not in spec:
        spec['components'] = {}
    
    created = []
    
    for ref in missing_refs:
        comp_type, comp_name = extract_ref_parts(ref)
        
        if comp_type is None:
            continue
        
        if comp_type not in spec['components']:
            spec['components'][comp_type] = {}
        
        if comp_name in spec['components'][comp_type]:
            continue  # Already exists
        
        # Create the missing component
        if comp_type == 'responses':
            spec['components'][comp_type][comp_name] = create_error_response(comp_name)
            created.append(f"Created response: {comp_name}")
        elif comp_type == 'schemas':
            spec['components'][comp_type][comp_name] = create_error_schema(comp_name)
            created.append(f"Created schema: {comp_name}")
    
    return created

def create_error_response(name):
    """Create a standard error response definition"""
    
    # Map common response names to descriptions
    descriptions = {
        'NotFoundError': 'The requested resource was not found',
        'NotFound': 'The requested resource was not found',
        'BadRequestError': 'Bad request due to invalid parameters',
        'BadRequest': 'Bad request due to invalid parameters',
        'UnauthorizedError': 'Authentication credentials are missing or invalid',
        'Unauthorized': 'Authentication credentials are missing or invalid',
        'ForbiddenError': 'The user does not have permission to perform this action',
        'Forbidden': 'The user does not have permission to perform this action',
        'ConflictError': 'Conflict with the current state of the resource',
        'Conflict': 'Conflict with the current state of the resource',
        'NotAcceptableError': 'The requested content type is not acceptable',
        'NotAcceptable': 'The requested content type is not acceptable',
        'UnsupportedMediaTypeError': 'The request content type is not supported',
        'UnsupportedMediaType': 'The request content type is not supported',
        'InternalServerError': 'An unexpected error occurred on the server',
        'InternalError': 'An unexpected error occurred on the server',
        'TooManyRequestsError': 'Too many requests - rate limit exceeded',
        'TooManyRequests': 'Too many requests - rate limit exceeded',
    }
    
    description = descriptions.get(name, 'Error response')
    
    return {
        'description': description,
        'content': {
            'application/json': {
                'schema': {
                    '$ref': '#/components/schemas/Error'
                }
            }
        }
    }

def create_error_schema(name):
    """Create a standard error schema definition"""
    
    if name == 'Error':
        return {
            'type': 'object',
            'description': 'Error response schema',
            'properties': {
                'code': {
                    'type': 'string',
                    'description': 'Error code identifier',
                    'pattern': '^[a-z_]+$',
                    'maxLength': 64,
                    'example': 'bad_request'
                },
                'message': {
                    'type': 'string',
                    'description': 'Human-readable error message',
                    'pattern': '^.{1,500}$',
                    'maxLength': 500,
                    'example': 'Invalid request parameters'
                },
                'details': {
                    'type': 'array',
                    'description': 'Optional details about the error',
                    'maxItems': 20,
                    'items': {
                        'type': 'string',
                        'pattern': '^.{1,200}$',
                        'maxLength': 200
                    }
                }
            },
            'required': ['code', 'message'],
            'additionalProperties': False
        }
    
    # Generic schema
    return {
        'type': 'object',
        'properties': {
            'message': {
                'type': 'string',
                'maxLength': 500
            }
        },
        'additionalProperties': False
    }

def fix_refs(input_file, output_file=None):
    """Fix broken $ref references in the spec"""
    
    if output_file is None:
        output_file = input_file.replace('.yaml', '-fixed-refs.yaml')
        if output_file == input_file:
            output_file = input_file.replace('.yaml', '') + '-fixed-refs.yaml'
    
    print("=" * 70)
    print("Fix Broken $ref References")
    print("=" * 70)
    print()
    
    # Read file
    print(f"Reading {input_file}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            spec = yaml.safe_load(f)
        print("SUCCESS")
    except FileNotFoundError:
        print(f"ERROR: File not found: {input_file}")
        return False
    except yaml.YAMLError as e:
        print(f"ERROR: YAML parsing error: {e}")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    
    print()
    
    # Find all $ref references
    print("Finding all $ref references...")
    all_refs = find_all_refs(spec)
    print(f"Found {len(all_refs)} references")
    print()
    
    # Check which ones are missing
    print("Checking for missing components...")
    missing_refs = set()
    
    for ref in all_refs:
        comp_type, comp_name = extract_ref_parts(ref)
        if comp_type is None:
            continue
        
        if 'components' not in spec:
            missing_refs.add(ref)
            continue
        
        if comp_type not in spec['components']:
            missing_refs.add(ref)
            continue
        
        if comp_name not in spec['components'][comp_type]:
            missing_refs.add(ref)
    
    if not missing_refs:
        print("SUCCESS: No missing references found!")
        print()
        print("Your spec is already valid.")
        return True
    
    print(f"Found {len(missing_refs)} missing references:")
    for ref in sorted(missing_refs):
        print(f"  - {ref}")
    print()
    
    # Create missing components
    print("Creating missing components...")
    created = create_missing_components(spec, missing_refs)
    
    for item in created:
        print(f"  {item}")
    print()
    print(f"SUCCESS: Created {len(created)} component(s)")
    print()
    
    # Save fixed spec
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
    print("Next steps:")
    print(f"  1. Open {output_file} in VSCode")
    print("  2. Run 42Crunch Security Audit")
    print("  3. The $ref errors should be fixed!")
    print()
    
    return True

def main():
    if len(sys.argv) < 2:
        print("Fix Broken $ref References")
        print("=" * 70)
        print()
        print("This tool fixes 'Failed to resolve $ref' errors by creating")
        print("missing component definitions.")
        print()
        print("Usage: python fix_refs.py <input.yaml> [output.yaml]")
        print()
        print("Example:")
        print("  python fix_refs.py 99-eam-api-v80-polished-final.yaml")
        print()
        print("Common causes of broken $refs:")
        print("  - Fixing tools added references to missing responses")
        print("  - Manual edits removed component definitions")
        print("  - Merge conflicts")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = fix_refs(input_file, output_file)
    
    if success:
        print("SUCCESS! Your $ref errors are fixed.")
        sys.exit(0)
    else:
        print("FAILED! Check errors above.")
        sys.exit(1)

if __name__ == '__main__':
    main()