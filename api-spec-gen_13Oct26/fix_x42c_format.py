#!/usr/bin/env python3
"""
Fix x-42c-format line break issue
Fixes the specific issue where x-42c-format and next property are on same line
"""

import sys
import re

def fix_x42c_format_issue(input_file: str, output_file: str = None):
    """Fix the x-42c-format line break issue"""
    
    if output_file is None:
        output_file = input_file.replace('.yaml', '-corrected.yaml')
    
    print(f"🔧 Fixing {input_file}...")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"❌ File not found: {input_file}")
        return False
    
    fixed_lines = []
    fixes_made = 0
    
    for i, line in enumerate(lines):
        # Check if line contains x-42c-format followed by another property on same line
        match = re.match(r'^(\s*)(x-42c-format:\s*\S+)\s{2,}(\w+:.*)$', line)
        
        if match:
            indent = match.group(1)
            format_part = match.group(2)
            next_property = match.group(3)
            
            # Determine indentation for next property
            # If it looks like a schema name (starts with capital), reduce indent by 4
            if next_property[0].isupper():
                # Schema name - should be less indented
                new_indent = ' ' * (len(indent) - 6) if len(indent) >= 6 else ''
            else:
                # Property name - keep similar indent
                new_indent = ' ' * (len(indent) - 2) if len(indent) >= 2 else ''
            
            fixes_made += 1
            print(f"  Line {i+1}: Fixing '{format_part}' and '{next_property}'")
            
            # Add the format line
            fixed_lines.append(f"{indent}{format_part}\n")
            # Add the next property on new line with correct indent
            fixed_lines.append(f"{new_indent}{next_property}\n")
        else:
            fixed_lines.append(line)
    
    if fixes_made == 0:
        print("✅ No x-42c-format issues found!")
        return True
    
    print(f"\n🔧 Fixed {fixes_made} issue(s)")
    
    # Write fixed content
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(fixed_lines)
        print(f"✅ Fixed file saved to: {output_file}")
        print(f"\nNext steps:")
        print(f"  1. Validate: python validate_yaml.py {output_file}")
        print(f"  2. Run 42Crunch audit on the corrected file")
        return True
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python fix_x42c_format.py <input.yaml> [output.yaml]")
        print("\nExample:")
        print("  python fix_x42c_format.py generated-api-spec-fixed-fixed.yaml")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = fix_x42c_format_issue(input_file, output_file)
    
    if success:
        print("\n✅ SUCCESS! File is now fixed.")
    else:
        print("\n❌ Fix failed. Check errors above.")
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()