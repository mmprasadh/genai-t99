#!/usr/bin/env python3
"""
Fix Line 38 Compact Mapping Issue
Specifically targets and fixes the compact mapping error on line 38
"""

import sys
import re

def fix_line_38_issue(input_file, output_file=None):
    """Fix the specific compact mapping issue"""
    
    if output_file is None:
        output_file = input_file.replace('.yaml', '-line38-fixed.yaml')
    
    print("=" * 70)
    print("Fix Line 38 Compact Mapping Issue")
    print("=" * 70)
    print()
    
    # Read file
    print(f"Reading {input_file}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        print(f"SUCCESS: Read {len(lines)} lines")
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    
    print()
    
    # Check line 38 (index 37)
    if len(lines) <= 37:
        print("ERROR: File has fewer than 38 lines")
        return False
    
    print(f"Checking line 38...")
    line = lines[37]
    print(f"Current content: {line.rstrip()}")
    print()
    
    # Look for the pattern: key: value (lots of spaces) key:
    match = re.match(r'^(\s+)(\S+):\s*(\S+)\s{5,}(\S+):\s*(.*)$', line)
    
    if not match:
        print("INFO: Line 38 appears to be correct already")
        print("No compact mapping found")
        return True
    
    # Fix the line
    indent = match.group(1)
    key1 = match.group(2)
    val1 = match.group(3)
    key2 = match.group(4)
    val2 = match.group(5)
    
    print(f"FOUND compact mapping:")
    print(f"  First property:  {key1}: {val1}")
    print(f"  Second property: {key2}: {val2 if val2 else '(empty)'}")
    print()
    
    # Replace line 37 and insert new line 38
    lines[37] = f"{indent}{key1}: {val1}\n"
    if val2.strip():
        lines.insert(38, f"{indent}{key2}: {val2}\n")
    else:
        lines.insert(38, f"{indent}{key2}:\n")
    
    print("FIXED:")
    print(f"  Line 38: {indent}{key1}: {val1}")
    print(f"  Line 39: {indent}{key2}: {val2 if val2 else ''}")
    print()
    
    # Save
    print(f"Saving to {output_file}...")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(lines)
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
    print("The compact mapping error on line 38 has been fixed!")
    print()
    print("Next steps:")
    print(f"  1. Open {output_file} in VSCode")
    print("  2. Verify line 38 no longer has the error")
    print("  3. Run 42Crunch Security Audit")
    print()
    
    return True

def main():
    if len(sys.argv) < 2:
        print("Fix Line 38 Compact Mapping Issue")
        print("=" * 70)
        print()
        print("Usage: python fix_line_38.py <input.yaml> [output.yaml]")
        print()
        print("Example:")
        print("  python fix_line_38.py 88-sharepoint-v10-with-security-secured-polished-final-fixed-refs.yaml")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = fix_line_38_issue(input_file, output_file)
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()