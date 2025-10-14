#!/usr/bin/env python3
"""
Check for ACTUAL 42Crunch Error Patterns
This finds the real issues, not false positives
"""

import sys
import re

def check_real_issues(file_path):
    """Check for patterns that actually cause 42Crunch errors"""
    print(f"🔍 Checking {file_path} for REAL 42Crunch error patterns...\n")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        return False
    
    real_issues = []
    
    for i, line in enumerate(lines, 1):
        # Pattern 1: Compact mapping with nested keys (ACTUAL ERROR)
        if re.search(r':\s*\{[^}]*:[^}]*\}', line):
            real_issues.append({
                'line': i,
                'type': 'Compact Nested Mapping',
                'content': line.strip(),
                'severity': 'ERROR'
            })
        
        # Pattern 2: Array with colon inside brackets (ACTUAL ERROR)
        if re.search(r':\s*\[[^\]]*:[^\]]*\]', line):
            real_issues.append({
                'line': i,
                'type': 'Compact Array with Keys',
                'content': line.strip(),
                'severity': 'ERROR'
            })
        
        # Pattern 3: Inline object definition (ACTUAL ERROR)
        if re.search(r'\w+:\s*\{type:', line):
            real_issues.append({
                'line': i,
                'type': 'Inline Object Definition',
                'content': line.strip(),
                'severity': 'ERROR'
            })
    
    if not real_issues:
        print("✅ SUCCESS: No problematic patterns found!")
        print("\nYour file should work with 42Crunch.")
        print("\nNext steps:")
        print("  1. Validate YAML: python validate_yaml.py", file_path)
        print("  2. Run 42Crunch audit in VSCode")
        return True
    
    print(f"🚨 Found {len(real_issues)} REAL issue(s) that need fixing:\n")
    print("=" * 80)
    
    for issue in real_issues:
        print(f"\nLine {issue['line']}: {issue['type']}")
        print(f"  Content: {issue['content']}")
        print(f"  Severity: {issue['severity']}")
    
    print("\n" + "=" * 80)
    print("\n💡 To fix these issues:")
    print(f"  python advanced_yaml_fixer.py {file_path}")
    
    return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python check_real_errors.py <file.yaml>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    success = check_real_issues(file_path)
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()