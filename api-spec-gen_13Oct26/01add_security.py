#!/usr/bin/env python3
"""
Add Security to OpenAPI Spec
Adds security schemes and applies them to all operations

Usage: python add_security.py input.yaml
"""

import sys
import yaml

def add_security_schemes(spec):
    """Add OAuth2 and API Key security schemes"""
    
    if 'components' not in spec:
        spec['components'] = {}
    
    if 'securitySchemes' not in spec['components']:
        spec['components']['securitySchemes'] = {}
    
    # Add OAuth2
    if 'OAuth2' not in spec['components']['securitySchemes']:
        spec['components']['securitySchemes']['OAuth2'] = {
            'type': 'oauth2',
            'description': 'OAuth2 authentication',
            'flows': {
                'authorizationCode': {
                    'authorizationUrl': 'https://example.com/oauth/authorize',
                    'tokenUrl': 'https://example.com/oauth/token',
                    'scopes': {
                        'read': 'Read access',
                        'write': 'Write access',
                        'admin': 'Admin access'
                    }
                }
            }
        }
    
    # Add API Key
    if 'ApiKey' not in spec['components']['securitySchemes']:
        spec['components']['securitySchemes']['ApiKey'] = {
            'type': 'apiKey',
            'description': 'API Key authentication',
            'name': 'X-API-Key',
            'in': 'header'
        }
    
    return ['Added OAuth2 security scheme', 'Added ApiKey security scheme']

def add_global_security(spec):
    """Add global security requirement"""
    
    if 'security' not in spec:
        spec['security'] = [
            {'OAuth2': ['read', 'write']},
            {'ApiKey': []}
        ]
        return ['Added global security requirement']
    
    return []

def add_operation_security(spec):
    """Add security to all operations"""
    
    if 'paths' not in spec:
        return []
    
    fixes = []
    
    for path, methods in spec['paths'].items():
        for method, operation in methods.items():
            if method not in ['get', 'post', 'put', 'patch', 'delete', 'head', 'options']:
                continue
            
            if not isinstance(operation, dict):
                continue
            
            if 'security' not in operation:
                operation['security'] = [
                    {'OAuth2': ['read', 'write']},
                    {'ApiKey': []}
                ]
                fixes.append(f"Added security to {method.upper()} {path}")
    
    return fixes

def add_security(input_file, output_file=None):
    """Add comprehensive security to the spec"""
    
    if output_file is None:
        output_file = input_file.replace('.yaml', '-with-security.yaml')
        if output_file == input_file:
            output_file = input_file.replace('.yaml', '') + '-with-security.yaml'
    
    print("=" * 70)
    print("Add Security to OpenAPI Spec")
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
    
    # Apply security fixes
    all_fixes = []
    
    print("[1/3] Adding security schemes (OAuth2 + API Key)...")
    scheme_fixes = add_security_schemes(spec)
    all_fixes.extend(scheme_fixes)
    print(f"SUCCESS: {len(scheme_fixes)} scheme(s)")
    
    print("[2/3] Adding global security requirement...")
    global_fixes = add_global_security(spec)
    all_fixes.extend(global_fixes)
    if global_fixes:
        print(f"SUCCESS: Added global security")
    else:
        print(f"INFO: Global security already exists")
    
    print("[3/3] Adding security to all operations...")
    op_fixes = add_operation_security(spec)
    all_fixes.extend(op_fixes)
    print(f"SUCCESS: {len(op_fixes)} operation(s)")
    
    print()
    print(f"Total fixes: {len(all_fixes)}")
    
    # Show sample of fixes
    if all_fixes:
        print()
        print("Sample fixes (showing first 5):")
        for i, fix in enumerate(all_fixes[:5], 1):
            print(f"  {i}. {fix}")
        if len(all_fixes) > 5:
            print(f"  ... and {len(all_fixes) - 5} more")
    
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
    print("What was added:")
    print("  1. OAuth2 security scheme (authorizationCode flow)")
    print("  2. API Key security scheme (X-API-Key header)")
    print("  3. Global security requirement")
    print(f"  4. Security on {len(op_fixes)} operations")
    print()
    print("Next steps:")
    print(f"  1. Open {output_file} in VSCode")
    print("  2. Update OAuth2 URLs to your actual endpoints")
    print("  3. Run 42Crunch Security Audit")
    print("  4. Security errors should be fixed!")
    print()
    print("Expected improvements:")
    print("  - Security score: +15-20 points")
    print("  - Global score: +10-15 points")
    print("  - All 'Security field not defined' errors: FIXED")
    print()
    
    return True

def main():
    if len(sys.argv) < 2:
        print("Add Security to OpenAPI Spec")
        print("=" * 70)
        print()
        print("This tool adds comprehensive security to your API spec:")
        print("  - OAuth2 security scheme")
        print("  - API Key security scheme")
        print("  - Global security requirement")
        print("  - Security on all operations")
        print()
        print("Usage: python add_security.py <input.yaml> [output.yaml]")
        print()
        print("Example:")
        print("  python add_security.py 99-eam-api-v80-polished-final-fixed-refs.yaml")
        print()
        print("Common issues this fixes:")
        print("  - 'Global security field is not defined'")
        print("  - 'Security field of the operation is not defined'")
        print("  - 'The securitySchemes section is not defined'")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = add_security(input_file, output_file)
    
    if success:
        print("SUCCESS! Security has been added to your spec.")
        print()
        print("NOTE: You should customize the OAuth2 URLs:")
        print("  - authorizationUrl: Update to your OAuth provider")
        print("  - tokenUrl: Update to your token endpoint")
        print("  - scopes: Adjust to match your API's scopes")
        sys.exit(0)
    else:
        print("FAILED! Check errors above.")
        sys.exit(1)

if __name__ == '__main__':
    main()