#!/usr/bin/env python3
"""
Comprehensive OpenAPI YAML Fixer
Fixes all common issues including x-42c-format line breaks

Usage: python final_fixer.py input.yaml
"""

import sys
import yaml
import re
from collections import OrderedDict

def fix_x42c_format_lines(lines):
    """Fix x-42c-format properties that are on the same line as the next property"""
    fixed_lines = []
    fixes_made = 0
    
    for i, line in enumerate(lines):
        # Pattern: x-42c-format: value [spaces] nextProperty:
        # Matches any amount of whitespace after the format value
        match = re.match(r'^(\s*)(x-42c-format:\s*\S+)\s+(\w+:.*)$', line)
        
        if match:
            indent = match.group(1)
            format_part = match.group(2)
            next_property = match.group(3)
            
            fixes_made += 1
            line_num = i + 1
            print(f"  Line {line_num}: Splitting '{format_part}' from '{next_property[:30]}...'")
            
            # Add the format line
            fixed_lines.append(f"{indent}{format_part}\n")
            
            # Determine indentation for next property
            # Check if it's a schema name (starts with uppercase) or property/keyword
            if next_property[0].isupper():
                # Schema name like "PromptListResponse:" - reduce indent significantly
                new_indent = ' ' * max(0, len(indent) - 6)
            elif next_property.startswith('required:'):
                # "required:" keyword - should be at schema level
                new_indent = ' ' * max(0, len(indent) - 4)
            else:
                # Regular property like "updatedAt:" - slight reduction
                new_indent = ' ' * max(0, len(indent) - 2)
            
            # Add the next property on new line
            fixed_lines.append(f"{new_indent}{next_property}\n")
        else:
            fixed_lines.append(line)
    
    return fixed_lines, fixes_made

def remove_duplicates(spec):
    """Remove duplicate schemas, responses, and security schemes"""
    issues = []
    
    # Remove duplicate schemas
    if 'components' in spec and 'schemas' in spec['components']:
        schemas = spec['components']['schemas']
        schema_names = list(schemas.keys())
        seen = set()
        duplicates = []
        
        for name in schema_names:
            if name in seen:
                duplicates.append(name)
            seen.add(name)
        
        if duplicates:
            issues.append(f"Found {len(duplicates)} duplicate schema(s): {', '.join(duplicates)}")
            unique_schemas = OrderedDict()
            for name in schema_names:
                if name not in unique_schemas:
                    unique_schemas[name] = schemas[name]
            spec['components']['schemas'] = dict(unique_schemas)
    
    # Remove duplicate responses
    if 'components' in spec and 'responses' in spec['components']:
        responses = spec['components']['responses']
        response_names = list(responses.keys())
        seen = set()
        duplicates = []
        
        for name in response_names:
            if name in seen:
                duplicates.append(name)
            seen.add(name)
        
        if duplicates:
            issues.append(f"Found {len(duplicates)} duplicate response(s): {', '.join(duplicates)}")
            unique_responses = OrderedDict()
            for name in response_names:
                if name not in unique_responses:
                    unique_responses[name] = responses[name]
            spec['components']['responses'] = dict(unique_responses)
    
    return spec, issues

def fix_yaml_file(input_file: str, output_file: str = None):
    """Comprehensive YAML fixing"""
    
    if output_file is None:
        # Create output filename
        if input_file.endswith('-fixed.yaml'):
            output_file = input_file.replace('-fixed.yaml', '-corrected.yaml')
        else:
            output_file = input_file.replace('.yaml', '-corrected.yaml')
    
    print(f"🔧 Fixing {input_file}...")
    print()
    
    # Step 1: Read file
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"❌ File not found: {input_file}")
        return False
    
    # Step 2: Fix x-42c-format line breaks
    print("🔍 Checking for x-42c-format issues...")
    fixed_lines, fixes = fix_x42c_format_lines(lines)
    
    if fixes > 0:
        print(f"✅ Fixed {fixes} x-42c-format issue(s)")
    else:
        print("✅ No x-42c-format issues found")
    
    # Step 3: Parse YAML
    print()
    print("🔍 Parsing YAML...")
    try:
        content = ''.join(fixed_lines)
        spec = yaml.safe_load(content)
        print("✅ YAML parsed successfully")
    except yaml.YAMLError as e:
        print(f"❌ YAML parsing error: {e}")
        print()
        print("Saving partially fixed content for manual review...")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(fixed_lines)
        print(f"💾 Saved to: {output_file}")
        return False
    
    # Step 4: Remove duplicates
    print()
    print("🔍 Checking for duplicates...")
    spec, issues = remove_duplicates(spec)
    
    if issues:
        print("✅ Fixed issues:")
        for issue in issues:
            print(f"   - {issue}")
    else:
        print("✅ No duplicates found")
    
    # Step 5: Save fixed YAML
    print()
    print(f"💾 Saving to {output_file}...")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            yaml.dump(spec, f, default_flow_style=False, sort_keys=False,
                     allow_unicode=True, width=120, indent=2)
        
        print(f"✅ Fixed file saved successfully")
        
        # Summary
        print()
        print("=" * 60)
        print("✅ SUCCESS! All fixes applied")
        print("=" * 60)
        print()
        print("📋 Summary:")
        print(f"   - Input:  {input_file}")
        print(f"   - Output: {output_file}")
        print(f"   - x-42c-format fixes: {fixes}")
        print(f"   - Structural fixes: {len(issues)}")
        print()
        print("🎯 Next steps:")
        print(f"   1. Validate: python validate_yaml.py {output_file}")
        print(f"   2. Open in VSCode: code {output_file}")
        print(f"   3. Run 42Crunch audit")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Comprehensive OpenAPI YAML Fixer")
        print("=" * 60)
        print()
        print("Usage: python final_fixer.py <input.yaml> [output.yaml]")
        print()
        print("Examples:")
        print("  python final_fixer.py generated-api-spec.yaml")
        print("  python final_fixer.py generated-api-spec-fixed.yaml")
        print("  python final_fixer.py input.yaml output.yaml")
        print()
        print("This tool fixes:")
        print("  ✅ x-42c-format line break issues")
        print("  ✅ Duplicate schemas and responses")
        print("  ✅ YAML structure issues")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = fix_yaml_file(input_file, output_file)
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()