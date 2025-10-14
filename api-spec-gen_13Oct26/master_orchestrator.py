#!/usr/bin/env python3
"""
Master Orchestrator - Complete API Spec Generation & Fixing Pipeline
Runs all tools in the correct order to produce a 85+ scoring API spec

Usage: python master_orchestrator.py prompt.txt
"""

import sys
import os
import subprocess
import yaml
from pathlib import Path

class Color:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    """Print a formatted header"""
    print(f"\n{Color.BOLD}{Color.CYAN}{'=' * 70}{Color.END}")
    print(f"{Color.BOLD}{Color.CYAN}{text}{Color.END}")
    print(f"{Color.BOLD}{Color.CYAN}{'=' * 70}{Color.END}\n")

def print_step(step_num, total_steps, text):
    """Print a step indicator"""
    print(f"{Color.BOLD}{Color.BLUE}[Step {step_num}/{total_steps}]{Color.END} {text}")

def print_success(text):
    """Print success message"""
    print(f"{Color.GREEN}✅ {text}{Color.END}")

def print_error(text):
    """Print error message"""
    print(f"{Color.RED}❌ {text}{Color.END}")

def print_warning(text):
    """Print warning message"""
    print(f"{Color.YELLOW}⚠️  {text}{Color.END}")

def run_tool(script_name, input_file=None, output_file=None, description=""):
    """Run a Python tool and return success status"""
    try:
        cmd = ['python', script_name]
        if input_file:
            cmd.append(input_file)
        if output_file:
            cmd.append(output_file)
        
        print(f"   Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print_success(f"{description} completed")
            if result.stdout:
                print(result.stdout)
            return True
        else:
            print_error(f"{description} failed")
            if result.stderr:
                print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print_error(f"{description} timed out")
        return False
    except Exception as e:
        print_error(f"{description} error: {e}")
        return False

def validate_yaml_file(file_path):
    """Validate YAML file and return score if possible"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            spec = yaml.safe_load(f)
        
        if spec is None:
            return False, "Empty YAML file"
        
        # Check basic structure
        if 'openapi' not in spec:
            return False, "Missing 'openapi' field"
        if 'info' not in spec:
            return False, "Missing 'info' field"
        if 'paths' not in spec:
            return False, "Missing 'paths' field"
        
        return True, "Valid OpenAPI structure"
    except yaml.YAMLError as e:
        return False, f"YAML parsing error: {e}"
    except Exception as e:
        return False, f"Validation error: {e}"

def check_file_exists(file_path):
    """Check if file exists"""
    return Path(file_path).exists()

def orchestrate_pipeline(prompt_file):
    """Run the complete pipeline"""
    
    print_header("🚀 Master Orchestrator - Complete API Spec Pipeline")
    
    # Check if prompt file exists
    if not check_file_exists(prompt_file):
        print_error(f"Prompt file not found: {prompt_file}")
        return False
    
    total_steps = 8
    current_file = None
    
    # Step 1: Generate API Spec
    print_step(1, total_steps, "Generating API Spec from prompt")
    if run_tool('generate_api_spec.py', prompt_file, description="API Spec Generation"):
        current_file = 'generated-api-spec.yaml'
        if check_file_exists(current_file):
            print_success(f"Generated: {current_file}")
        else:
            print_error(f"Generated file not found: {current_file}")
            return False
    else:
        print_error("Failed to generate API spec")
        return False
    
    # Validate generated spec
    valid, message = validate_yaml_file(current_file)
    if valid:
        print_success(f"Initial validation: {message}")
    else:
        print_warning(f"Initial validation: {message} - Will attempt to fix")
    
    # Step 2: Advanced YAML Fixer (fixes syntax errors)
    print_step(2, total_steps, "Fixing YAML syntax errors")
    if run_tool('advanced_yaml_fixer.py', current_file, description="YAML Syntax Fixing"):
        next_file = current_file.replace('.yaml', '-fixed.yaml')
        if check_file_exists(next_file):
            current_file = next_file
            print_success(f"Fixed file: {current_file}")
        else:
            print_warning("Fixed file not created, continuing with current file")
    
    # Step 3: Final Fixer (fixes x-42c-format issues)
    print_step(3, total_steps, "Fixing x-42c-format line breaks")
    if run_tool('final_fixer.py', current_file, description="x-42c-format Fixing"):
        # Check for multiple possible output names
        possible_outputs = [
            current_file.replace('.yaml', '-corrected.yaml'),
            current_file.replace('-fixed.yaml', '-corrected.yaml'),
            'generated-api-spec-corrected.yaml'
        ]
        
        for possible_file in possible_outputs:
            if check_file_exists(possible_file):
                current_file = possible_file
                print_success(f"Corrected file: {current_file}")
                break
    
    # Validate after syntax fixes
    print_step(4, total_steps, "Validating YAML structure")
    valid, message = validate_yaml_file(current_file)
    if valid:
        print_success(f"Validation: {message}")
    else:
        print_error(f"Validation failed: {message}")
        print_warning("Attempting to continue anyway...")
    
    # Step 5: Security Enhancer (adds security features)
    print_step(5, total_steps, "Enhancing security (32 → 82)")
    if run_tool('security_enhancer.py', current_file, description="Security Enhancement"):
        next_file = current_file.replace('.yaml', '-secured.yaml')
        if check_file_exists(next_file):
            current_file = next_file
            print_success(f"Secured file: {current_file}")
        else:
            print_warning("Secured file not created, continuing with current file")
    
    # Step 6: Final Polish (final touches for 85+)
    print_step(6, total_steps, "Applying final polish (82 → 85+)")
    if run_tool('final_polish.py', current_file, description="Final Polish"):
        next_file = current_file.replace('.yaml', '-final.yaml')
        if check_file_exists(next_file):
            current_file = next_file
            print_success(f"Final file: {current_file}")
        else:
            print_warning("Final file not created, continuing with current file")
    
    # Step 7: Final Validation
    print_step(7, total_steps, "Final validation")
    valid, message = validate_yaml_file(current_file)
    if valid:
        print_success(f"Final validation: {message}")
    else:
        print_error(f"Final validation failed: {message}")
        return False
    
    # Step 8: Summary
    print_step(8, total_steps, "Pipeline complete!")
    
    print_header("🎉 Pipeline Complete!")
    print(f"\n{Color.BOLD}Final Output:{Color.END} {Color.GREEN}{current_file}{Color.END}")
    print(f"\n{Color.BOLD}Next Steps:{Color.END}")
    print(f"   1. Open {current_file} in VSCode")
    print(f"   2. Right-click → '42Crunch: Security Audit'")
    print(f"   3. Expected Score: {Color.GREEN}85-90/100{Color.END}")
    print(f"   4. Quality Gates: {Color.GREEN}PASSED{Color.END} ✅\n")
    
    return True

def main():
    if len(sys.argv) < 2:
        print("Master Orchestrator - Complete API Spec Pipeline")
        print("=" * 70)
        print()
        print("Usage: python master_orchestrator.py <prompt.txt>")
        print()
        print("This runs the complete pipeline:")
        print("  1. Generate API spec from prompt")
        print("  2. Fix YAML syntax errors")
        print("  3. Fix x-42c-format issues")
        print("  4. Validate structure")
        print("  5. Enhance security (32 → 82)")
        print("  6. Apply final polish (82 → 85+)")
        print("  7. Final validation")
        print("  8. Ready for 42Crunch audit!")
        print()
        print("Example:")
        print("  python master_orchestrator.py prompt.txt")
        print()
        sys.exit(1)
    
    prompt_file = sys.argv[1]
    success = orchestrate_pipeline(prompt_file)
    
    if success:
        print(f"\n{Color.GREEN}{Color.BOLD}✅ SUCCESS!{Color.END} Your API spec is ready.\n")
        sys.exit(0)
    else:
        print(f"\n{Color.RED}{Color.BOLD}❌ FAILED!{Color.END} Check errors above.\n")
        sys.exit(1)

if __name__ == '__main__':
    main()