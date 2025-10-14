#!/usr/bin/env python3
"""
API Spec Fixer Helper
Interactive tool to determine which scripts to run based on your current score

Usage: python spec_fixer_helper.py
"""

import sys

def print_header(text):
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70 + "\n")

def get_score():
    """Ask user for their current score"""
    while True:
        try:
            score = input("What is your current 42Crunch score? (0-100): ").strip()
            score = int(score)
            if 0 <= score <= 100:
                return score
            else:
                print("Please enter a number between 0 and 100")
        except ValueError:
            print("Please enter a valid number")
        except KeyboardInterrupt:
            print("\nExiting...")
            sys.exit(0)

def get_filename():
    """Ask user for their spec filename"""
    filename = input("What is your API spec filename? (e.g., my-api.yaml): ").strip()
    return filename

def recommend_tools(score, filename):
    """Recommend which tools to run based on score"""
    
    print_header("Recommendations Based on Score: " + str(score))
    
    if score < 50:
        print("Your score is LOW (< 50). You need comprehensive fixes.\n")
        print("Run these commands in order:")
        print()
        print(f"1. python security_enhancer.py {filename}")
        output1 = filename.replace('.yaml', '-secured.yaml')
        print(f"   Creates: {output1}")
        print(f"   Expected score after: 70-80")
        print()
        print(f"2. python final_polish_v2.py {output1}")
        output2 = output1.replace('.yaml', '-polished.yaml')
        print(f"   Creates: {output2}")
        print(f"   Expected score after: 80-84")
        print()
        print(f"3. python fix_remaining_issues.py {output2}")
        output3 = output2.replace('.yaml', '-final.yaml')
        print(f"   Creates: {output3}")
        print(f"   Expected score after: 85-90")
        print()
        print(f"4. Open {output3} in VSCode and run 42Crunch audit")
        print(f"   Quality Gates: Should PASS!")
        
    elif score < 70:
        print("Your score is MEDIUM (50-70). You need security enhancements.\n")
        print("Run these commands in order:")
        print()
        print(f"1. python security_enhancer.py {filename}")
        output1 = filename.replace('.yaml', '-secured.yaml')
        print(f"   Creates: {output1}")
        print(f"   Expected score after: 75-82")
        print()
        print(f"2. python final_polish_v2.py {output1}")
        output2 = output1.replace('.yaml', '-polished.yaml')
        print(f"   Creates: {output2}")
        print(f"   Expected score after: 82-85")
        print()
        print(f"3. python fix_remaining_issues.py {output2}")
        output3 = output2.replace('.yaml', '-final.yaml')
        print(f"   Creates: {output3}")
        print(f"   Expected score after: 85-90")
        print()
        print(f"4. Open {output3} in VSCode and run 42Crunch audit")
        print(f"   Quality Gates: Should PASS!")
        
    elif score < 80:
        print("Your score is GOOD (70-80). You need polish and constraints.\n")
        print("Run these commands in order:")
        print()
        print(f"1. python final_polish_v2.py {filename}")
        output1 = filename.replace('.yaml', '-polished.yaml')
        print(f"   Creates: {output1}")
        print(f"   Expected score after: 82-85")
        print()
        print(f"2. python fix_remaining_issues.py {output1}")
        output2 = output1.replace('.yaml', '-final.yaml')
        print(f"   Creates: {output2}")
        print(f"   Expected score after: 85-90")
        print()
        print(f"3. Open {output2} in VSCode and run 42Crunch audit")
        print(f"   Quality Gates: Should PASS!")
        
    elif score < 85:
        print("Your score is HIGH (80-85). You're almost there!\n")
        print("Run these commands in order:")
        print()
        print(f"1. python fix_remaining_issues.py {filename}")
        output1 = filename.replace('.yaml', '-final.yaml')
        print(f"   Creates: {output1}")
        print(f"   Expected score after: 85-90")
        print()
        print(f"2. Open {output1} in VSCode and run 42Crunch audit")
        print(f"   Quality Gates: Should PASS!")
        
    else:
        print("Your score is EXCELLENT (85+)! Quality gates should already pass.\n")
        print("Optional: Run for perfection:")
        print()
        print(f"python fix_remaining_issues.py {filename}")
        output1 = filename.replace('.yaml', '-final.yaml')
        print(f"Creates: {output1}")
        print(f"Expected score after: 88-95")
        print()
        print("But you're already good to go! Congratulations!")
    
    print()
    print("=" * 70)
    print()

def main():
    print_header("API Spec Fixer Helper")
    
    print("This tool will tell you which scripts to run based on your current score.")
    print()
    
    # Get information
    score = get_score()
    filename = get_filename()
    
    # Give recommendations
    recommend_tools(score, filename)
    
    # Additional info
    print("Need more help? See these guides:")
    print("  - EXISTING_SPEC_GUIDE.md - Complete guide for existing specs")
    print("  - WINDOWS_FIX.md - If you get emoji errors")
    print()
    print("Questions about specific issues?")
    print("  Run 42Crunch audit first, then check the error messages.")
    print()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)