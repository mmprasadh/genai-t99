#!/usr/bin/env python3
"""
Fix duplicate schemas in OpenAPI YAML files
Usage: python fix_duplicate_schemas.py input.yaml output.yaml

Examples:
  python fix_duplicate_schemas.py api-spec.yaml
  python fix_duplicate_schemas.py api-spec.yaml -o fixed-spec.yaml

# 1. Python YAML validation
python -c "import yaml; yaml.safe_load(open('generated-api-spec.yaml'))"

"""

import sys
import yaml
from collections import OrderedDict

def fix_duplicate_schemas(input_file: str, output_file: str = None):
    """
    Fix duplicate schemas and other duplicate keys in OpenAPI YAML files
    """
    if output_file is None:
        output_file = input_file.replace('.yaml', '-fixed.yaml')
    
    print(f"📖 Reading {input_file}...")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            spec = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"❌ File not found: {input_file}")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"❌ YAML parsing error: {e}")
        sys.exit(1)
    
    changes_made = False
    
    # Fix duplicate schemas
    if 'components' in spec and 'schemas' in spec['components']:
        schemas = spec['components']['schemas']
        schema_names = list(schemas.keys())
        
        # Detect duplicates
        seen = {}
        duplicates = []
        
        for idx, name in enumerate(schema_names):
            if name in seen:
                duplicates.append((name, idx))
            else:
                seen[name] = idx
        
        if duplicates:
            print(f"\n⚠️  Found {len(duplicates)} duplicate schema(s):")
            for name, idx in duplicates:
                print(f"   - '{name}' (occurrence #{idx + 1})")
            
            print("\n🔧 Removing duplicates (keeping first occurrence)...")
            
            # Rebuild schemas without duplicates
            unique_schemas = OrderedDict()
            for name in schema_names:
                if name not in unique_schemas:
                    unique_schemas[name] = schemas[name]
            
            spec['components']['schemas'] = dict(unique_schemas)
            changes_made = True
            print(f"✅ Removed {len(duplicates)} duplicate schema(s)")
    
    # Fix duplicate responses
    if 'components' in spec and 'responses' in spec['components']:
        responses = spec['components']['responses']
        response_names = list(responses.keys())
        
        seen = {}
        duplicates = []
        
        for idx, name in enumerate(response_names):
            if name in seen:
                duplicates.append((name, idx))
            else:
                seen[name] = idx
        
        if duplicates:
            print(f"\n⚠️  Found {len(duplicates)} duplicate response(s):")
            for name, idx in duplicates:
                print(f"   - '{name}' (occurrence #{idx + 1})")
            
            print("\n🔧 Removing duplicates (keeping first occurrence)...")
            
            unique_responses = OrderedDict()
            for name in response_names:
                if name not in unique_responses:
                    unique_responses[name] = responses[name]
            
            spec['components']['responses'] = dict(unique_responses)
            changes_made = True
            print(f"✅ Removed {len(duplicates)} duplicate response(s)")
    
    # Fix duplicate security schemes
    if 'components' in spec and 'securitySchemes' in spec['components']:
        schemes = spec['components']['securitySchemes']
        scheme_names = list(schemes.keys())
        
        seen = {}
        duplicates = []
        
        for idx, name in enumerate(scheme_names):
            if name in seen:
                duplicates.append((name, idx))
            else:
                seen[name] = idx
        
        if duplicates:
            print(f"\n⚠️  Found {len(duplicates)} duplicate security scheme(s):")
            for name, idx in duplicates:
                print(f"   - '{name}' (occurrence #{idx + 1})")
            
            print("\n🔧 Removing duplicates (keeping first occurrence)...")
            
            unique_schemes = OrderedDict()
            for name in scheme_names:
                if name not in unique_schemes:
                    unique_schemes[name] = schemes[name]
            
            spec['components']['securitySchemes'] = dict(unique_schemes)
            changes_made = True
            print(f"✅ Removed {len(duplicates)} duplicate security scheme(s)")
    
    if not changes_made:
        print("\n✅ No duplicate keys found - file is clean!")
        return
    
    # Save fixed YAML
    print(f"\n💾 Saving fixed specification to {output_file}...")
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            yaml.dump(spec, f, default_flow_style=False, sort_keys=False, 
                     allow_unicode=True, width=120, indent=2)
        
        print(f"✅ Fixed specification saved to: {output_file}")
        print("\n📋 Next steps:")
        print(f"  1. Review the fixed file: code {output_file}")
        print(f"  2. Run 42Crunch security audit")
        print(f"  3. Compare with original if needed")
        
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        sys.exit(1)

def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Fix duplicate schemas in OpenAPI YAML files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python fix_duplicate_schemas.py api-spec.yaml
  python fix_duplicate_schemas.py api-spec.yaml -o fixed-spec.yaml
        '''
    )
    
    parser.add_argument('input', help='Input YAML file to fix')
    parser.add_argument('-o', '--output', help='Output file path (default: input-fixed.yaml)')
    
    args = parser.parse_args()
    
    fix_duplicate_schemas(args.input, args.output)

if __name__ == '__main__':
    main()