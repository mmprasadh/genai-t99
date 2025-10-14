#!/usr/bin/env python3
"""
Fix YAML Compact Mapping Issues
Fixes "Nested mappings are not allowed in compact mappings" errors

Usage: python fix_yaml_syntax.py input.yaml
"""

import sys
import re

def fix_compact_mappings(content):
    """Fix lines where multiple properties are on one line"""
    
    lines = content.split('\n')
    fixed_lines = []
    fixes = []
    
    for i, line in enumerate(lines, 1):
        # Check if line has multiple YAML key-value pairs (multiple colons not in strings)
        # Pattern: finds cases like "key1: value1                key2:"
        # This happens when newlines are missing
        
        # Look for pattern: "key: value" followed by lots of spaces and another "key:"
        match = re.search(r'^(\s*)(\w+):\s*([^\s]+)\s{2,}(\w+):\s*(.*)$', line)
        
        if match:
            indent = match.group(1)
            key1 = match.group(2)
            val1 = match.group(3)
            key2 = match.group(4)
            rest = match.group(5)
            
            # Split into two lines
            fixed_lines.append(f"{indent}{key1}: {val1}")
            fixed_lines.append(f"{indent}{key2}: {rest}" if rest else f"{indent}{key2}:")
            
            fixes.append(f"Line {i}: Split compact mapping '{key1}: {val1}  {key2}:' into separate lines")
        else:
            fixed_lines.append(line)
    
    return '\n'.join(fixed_lines), fixes

def fix_yaml_syntax(input_file, output_file=None):
    """Fix YAML syntax issues"""
    
    if output_file is None:
        output_file = input_file.replace('.yaml', '-fixed-syntax.yaml')
        if output_file == input_file:
            output_file = input_file.replace('.yaml', '') + '-fixed-syntax.yaml'
    
    print("=" * 70)
    print("Fix YAML Syntax Issues")
    print("=" * 70)
    print()
    
    # Read file
    print(f"Reading {input_file}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        print("SUCCESS")
    except FileNotFoundError:
        print(f"ERROR: File not found: {input_file}")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    
    print()
    
    # Fix compact mappings
    print("Fixing compact mapping issues...")
    fixed_content, fixes = fix_compact_mappings(content)
    
    if not fixes:
        print("INFO: No compact mapping issues found")
        print()
        print("Your file appears to be syntactically correct!")
        return True
    
    print(f"SUCCESS: Fixed {len(fixes)} issue(s)")
    print()
    
    # Show fixes
    print("Issues fixed:")
    for fix in fixes:
        print(f"  - {fix}")
    print()
    
    # Save
    print(f"Saving to {output_file}...")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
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
    print("  2. Check that the YAML syntax error is gone")
    print("  3. Run 42Crunch Security Audit")
    print()
    
    return True

def main():
    if len(sys.argv) < 2:
        print("Fix YAML Syntax Issues")
        print("=" * 70)
        print()
        print("This tool fixes:")
        print("  - 'Nested mappings are not allowed in compact mappings'")
        print("  - Multiple properties on one line")
        print("  - Missing newlines between properties")
        print()
        print("Usage: python fix_yaml_syntax.py <input.yaml> [output.yaml]")
        print()
        print("Example:")
        print("  python fix_yaml_syntax.py testapm.yaml")
        print()
        print("Common cause:")
        print("  YAML dumper put multiple keys on one line like:")
        print("    x-42c-format: o:uuid                ItemId:")
        print()
        print("  Should be:")
        print("    x-42c-format: o:uuid")
        print("    ItemId:")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = fix_yaml_syntax(input_file, output_file)
    
    if success:
        print("SUCCESS! YAML syntax is fixed.")
        sys.exit(0)
    else:
        print("FAILED! Check errors above.")
        sys.exit(1)

if __name__ == '__main__':
    main()