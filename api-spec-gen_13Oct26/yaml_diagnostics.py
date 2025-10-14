#!/usr/bin/env python3
"""
YAML Syntax Diagnostic Tool
Identifies and reports specific syntax issues in YAML files

Usage: python yaml_diagnostics.py input.yaml
"""

import sys
import re

def diagnose_yaml(file_path: str, focus_lines: list = None):
    """
    Diagnose YAML syntax issues
    focus_lines: list of line numbers to focus on (1-indexed)
    """
    print(f"🔍 Analyzing {file_path}...\n")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        sys.exit(1)
    
    issues = []
    
    # If focus lines specified, prioritize those
    if focus_lines:
        line_range = focus_lines
    else:
        line_range = range(1, len(lines) + 1)
    
    for line_num in line_range:
        if line_num > len(lines):
            continue
            
        line = lines[line_num - 1]
        line_stripped = line.strip()
        
        # Issue 1: Compact mapping with nested objects
        if re.search(r':\s*\{.*:.*\}', line):
            issues.append({
                'line': line_num,
                'type': 'Compact Nested Mapping',
                'severity': 'ERROR',
                'content': line.rstrip(),
                'description': 'Inline object with nested key-value pairs',
                'fix': 'Convert to multi-line format'
            })
        
        # Issue 2: Array used as map key
        if re.search(r':\s*\[.*:.*\]', line):
            issues.append({
                'line': line_num,
                'type': 'Array as Map Key',
                'severity': 'ERROR',
                'content': line.rstrip(),
                'description': 'Array containing key-value pairs used as implicit key',
                'fix': 'Convert array to proper map structure'
            })
        
        # Issue 3: Implicit key without value
        if line_stripped.endswith(':') and line_num < len(lines):
            next_line = lines[line_num]
            current_indent = len(line) - len(line.lstrip())
            next_indent = len(next_line) - len(next_line.lstrip())
            
            if next_line.strip() and next_indent <= current_indent:
                issues.append({
                    'line': line_num,
                    'type': 'Implicit Key Error',
                    'severity': 'ERROR',
                    'content': line.rstrip(),
                    'description': 'Key without proper value or incorrect indentation',
                    'fix': 'Add value or fix indentation of next line'
                })
        
        # Issue 4: Multi-line implicit key
        if re.search(r':\s*$', line) and line_num < len(lines) - 1:
            next_line = lines[line_num]
            if next_line.strip().startswith('-'):
                # Check if it's trying to use array as key
                if re.search(r'-\s+\w+:', next_line):
                    issues.append({
                        'line': line_num,
                        'type': 'Multi-line Implicit Key',
                        'severity': 'ERROR',
                        'content': line.rstrip() + '\n    ' + next_line.rstrip(),
                        'description': 'Array structure used as implicit map key',
                        'fix': 'Restructure to use proper map syntax'
                    })
        
        # Issue 5: Inconsistent indentation
        if line_stripped and not line_stripped.startswith('#'):
            indent = len(line) - len(line.lstrip())
            if indent % 2 != 0:
                issues.append({
                    'line': line_num,
                    'type': 'Inconsistent Indentation',
                    'severity': 'WARNING',
                    'content': line.rstrip(),
                    'description': f'Indentation is {indent} spaces (should be multiple of 2)',
                    'fix': 'Use consistent 2-space indentation'
                })
    
    # Report findings
    if not issues:
        print("✅ No syntax issues detected!")
        return
    
    print(f"⚠️  Found {len(issues)} issue(s):\n")
    
    errors = [i for i in issues if i['severity'] == 'ERROR']
    warnings = [i for i in issues if i['severity'] == 'WARNING']
    
    if errors:
        print(f"🚨 ERRORS ({len(errors)}):")
        print("=" * 80)
        for issue in errors:
            print(f"\nLine {issue['line']}: {issue['type']}")
            print(f"  Severity: {issue['severity']}")
            print(f"  Content: {issue['content']}")
            print(f"  Issue: {issue['description']}")
            print(f"  Fix: {issue['fix']}")
            print("-" * 80)
    
    if warnings:
        print(f"\n⚠️  WARNINGS ({len(warnings)}):")
        print("=" * 80)
        for issue in warnings:
            print(f"\nLine {issue['line']}: {issue['type']}")
            print(f"  Content: {issue['content']}")
            print(f"  Issue: {issue['description']}")
            print(f"  Fix: {issue['fix']}")
            print("-" * 80)
    
    # Show context around error lines
    if errors:
        print("\n📋 Context view of error regions:")
        print("=" * 80)
        for issue in errors:
            line_num = issue['line']
            start = max(0, line_num - 3)
            end = min(len(lines), line_num + 2)
            
            print(f"\nAround line {line_num}:")
            for i in range(start, end):
                marker = ">>> " if i + 1 == line_num else "    "
                print(f"{marker}{i+1:4d} | {lines[i].rstrip()}")
        print("=" * 80)
    
    # Suggest fixes
    print("\n💡 Suggested fixes:")
    print("=" * 80)
    print("1. Run: python advanced_yaml_fixer.py", file_path)
    print("2. Or manually fix the issues above")
    print("\nCommon patterns to fix:")
    print("  ❌ schema: {type: string}")
    print("  ✅ schema:")
    print("      type: string")
    print()
    print("  ❌ items: [type: string]")
    print("  ✅ items:")
    print("      type: string")
    print()
    print("  ❌ scopes: [read:data, write:data]")
    print("  ✅ scopes:")
    print("      - read:data")
    print("      - write:data")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Diagnose YAML syntax issues',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python yaml_diagnostics.py generated-api-spec.yaml
  python yaml_diagnostics.py api-spec.yaml --lines 297 305 306
        '''
    )
    
    parser.add_argument('input', help='YAML file to diagnose')
    parser.add_argument('--lines', nargs='+', type=int, help='Specific line numbers to check')
    
    args = parser.parse_args()
    
    diagnose_yaml(args.input, args.lines)

if __name__ == '__main__':
    main()