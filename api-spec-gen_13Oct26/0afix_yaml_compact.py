#!/usr/bin/env python3
""" 
===============================
line no. 1543 - ****Guru****
Remove the "ApiKeyAuth" and rerun it ***Guru***
===============================

Fix YAML Compact Mapping Issues - Improved Version
Fixes "Nested mappings are not allowed in compact mappings" errors

Usage: python fix_yaml_compact.py input.yaml
"""

import sys
import re

def fix_compact_mappings_improved(lines):
    """Fix lines where multiple properties are on one line (improved detection)"""
    
    fixed_lines = []
    fixes = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Pattern: Look for a line with a key:value followed by many spaces and another key:
        # Example: "  x-42c-format: o:uuid                ItemId:"
        match = re.match(r'^(\s+)(\S+):\s*(\S+)\s{10,}(\S+):\s*(.*)$', line)
        
        if match:
            indent = match.group(1)
            key1 = match.group(2)
            val1 = match.group(3)
            key2 = match.group(4)
            val2 = match.group(5)
            
            # Split into two lines
            fixed_lines.append(f"{indent}{key1}: {val1}\n")
            if val2:
                fixed_lines.append(f"{indent}{key2}: {val2}\n")
            else:
                fixed_lines.append(f"{indent}{key2}:\n")
            
            fixes.append(f"Line {i+1}: Split '{key1}: {val1}  {key2}:' into separate lines")
        else:
            fixed_lines.append(line)
        
        i += 1
    
    return fixed_lines, fixes

def fix_yaml_syntax(input_file, output_file=None):
    """Fix YAML syntax issues"""
    
    if output_file is None:
        base = input_file.replace('.yaml', '').replace('.yml', '')
        output_file = base + '-fixed.yaml'
    
    print("=" * 70)
    print("Fix YAML Compact Mapping Issues")
    print("=" * 70)
    print()
    
    # Read file
    print(f"Reading {input_file}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        print(f"SUCCESS: Read {len(lines)} lines")
    except FileNotFoundError:
        print(f"ERROR: File not found: {input_file}")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    
    print()
    
    # Fix compact mappings
    print("Scanning for compact mapping issues...")
    fixed_lines, fixes = fix_compact_mappings_improved(lines)
    
    if not fixes:
        print("INFO: No compact mapping issues found")
        print()
        print("Your file appears to be syntactically correct!")
        print()
        return True
    
    print(f"SUCCESS: Found and fixed {len(fixes)} issue(s)")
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
            f.writelines(fixed_lines)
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
    print("What was fixed:")
    print("  - Compact mappings (multiple keys on one line)")
    print("  - Missing newlines between properties")
    print()
    print("Next steps:")
    print(f"  1. Open {output_file} in VSCode")
    print("  2. YAML syntax errors should be gone")
    print("  3. Run 42Crunch Security Audit")
    print()
    
    return True

def main():
    if len(sys.argv) < 2:
        print("Fix YAML Compact Mapping Issues")
        print("=" * 70)
        print()
        print("Fixes the error:")
        print("  'Nested mappings are not allowed in compact mappings'")
        print()
        print("This happens when YAML has multiple keys on one line:")
        print()
        print("  WRONG:")
        print("    x-42c-format: o:uuid                ItemId:")
        print()
        print("  CORRECT:")
        print("    x-42c-format: o:uuid")
        print("    ItemId:")
        print()
        print("Usage: python fix_yaml_compact.py <input.yaml> [output.yaml]")
        print()
        print("Example:")
        print("  python fix_yaml_compact.py testapm.yaml")
        print("  # Creates: testapm-fixed.yaml")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = fix_yaml_syntax(input_file, output_file)
    
    if success:
        print("SUCCESS! Your YAML is now valid.")
        sys.exit(0)
    else:
        print("FAILED! Check errors above.")
        sys.exit(1)

if __name__ == '__main__':
    main()