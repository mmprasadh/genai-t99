#!/usr/bin/env python3
"""
Prasadh: Program to generate a new API Spec based on the prompt.txt file
Windows-Safe API Spec Fixer
Fixes all issues without emoji characters

Usage: python fix_all.py prompt.txt
"""

import sys
import os
import subprocess
import yaml
from pathlib import Path

def print_header(text):
    """Print header without emojis"""
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70 + "\n")

def print_step(step_num, total_steps, text):
    """Print step indicator"""
    print(f"[Step {step_num}/{total_steps}] {text}")

def print_success(text):
    """Print success message"""
    print(f"SUCCESS: {text}")

def print_error(text):
    """Print error message"""
    print(f"ERROR: {text}")

def print_warning(text):
    """Print warning message"""
    print(f"WARNING: {text}")

def validate_yaml_file(file_path):
    """Validate YAML file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            spec = yaml.safe_load(f)
        
        if spec is None:
            return False, "Empty YAML file"
        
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

def run_python_script(script_content, script_name):
    """Write and run a Python script"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        result = subprocess.run(
            [sys.executable, script_name],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def fix_all(prompt_file):
    """Complete fixing pipeline"""
    
    print_header("API Spec Generation and Fixing Pipeline")
    
    if not check_file_exists(prompt_file):
        print_error(f"Prompt file not found: {prompt_file}")
        return False
    
    # Read prompt
    print("Reading prompt file...")
    with open(prompt_file, 'r', encoding='utf-8') as f:
        prompt_text = f.read()
    print_success(f"Read prompt: {len(prompt_text)} characters")
    
    current_file = None
    total_steps = 7
    
    # Step 1: Generate with Azure OpenAI (no emojis in output)
    print_step(1, total_steps, "Generating API Spec")
    
    # Import here to avoid emoji issues
    try:
        from openai import AzureOpenAI
        
        client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version="2024-10-21",
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
        )
        
        deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4")
        
        # System prompt (no emojis)
        system_prompt = """You are an OpenAPI 3.0.3 specification generator.

CRITICAL: Generate ONLY valid block-style YAML. Never use flow style or put multiple properties on one line.

MANDATORY YAML RULES:
1. Use block style - NEVER flow style (no {})
2. One property per line
3. 2-space indentation
4. Each property on separate line

WRONG:
pattern: '^[a-z]+$' maxLength: 100
properties: {id: {type: string}}

CORRECT:
pattern: '^[a-z]+$'
maxLength: 100
properties:
  id:
    type: string

Generate a complete OpenAPI 3.0.3 spec with security best practices."""
        
        user_prompt = f"""Generate an OpenAPI 3.0.3 spec for: {prompt_text}

Requirements:
- Include ALL CRUD operations
- Add security (OAuth2 AND API Key)
- Add patterns, maxLength to all strings
- Add format to all integers
- Add additionalProperties: false
- Add all response codes (200, 201, 400, 401, 403, 404, 409, 429, 500)

Return ONLY valid YAML, no markdown blocks."""
        
        print("Calling Azure OpenAI...")
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0,
            max_tokens=16000
        )
        
        spec_yaml = response.choices[0].message.content.strip()
        
        # Clean markdown
        if '```yaml' in spec_yaml:
            spec_yaml = spec_yaml.split('```yaml\n', 1)[1].rsplit('\n```', 1)[0]
        elif '```' in spec_yaml:
            spec_yaml = spec_yaml.split('```\n', 1)[1].rsplit('\n```', 1)[0]
        
        current_file = 'generated-api-spec.yaml'
        with open(current_file, 'w', encoding='utf-8') as f:
            f.write(spec_yaml)
        
        print_success(f"Generated: {current_file}")
        
    except Exception as e:
        print_error(f"Generation failed: {e}")
        return False
    
    # Step 2: Validate initial spec
    print_step(2, total_steps, "Validating generated spec")
    valid, message = validate_yaml_file(current_file)
    if valid:
        print_success(message)
    else:
        print_warning(f"{message} - Will attempt to fix")
    
    # Step 3: Fix YAML syntax if needed
    print_step(3, total_steps, "Fixing YAML syntax")
    
    # Run advanced_yaml_fixer inline
    try:
        with open(current_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Fix compact mappings
        lines = content.split('\n')
        fixed_lines = []
        
        for line in lines:
            # Skip if line has multiple colons (compact mapping)
            if line.count(':') > 1 and '{' not in line:
                # Split and reformat
                indent = len(line) - len(line.lstrip())
                parts = line.split()
                if len(parts) >= 2:
                    fixed_lines.append(' ' * indent + parts[0])
                    for part in parts[1:]:
                        if ':' in part:
                            key_val = part.split(':', 1)
                            fixed_lines.append(' ' * (indent + 2) + key_val[0] + ':' + (f' {key_val[1]}' if len(key_val) > 1 and key_val[1] else ''))
                        else:
                            fixed_lines.append(' ' * (indent + 2) + part)
            else:
                fixed_lines.append(line)
        
        fixed_content = '\n'.join(fixed_lines)
        
        # Try to parse
        try:
            yaml.safe_load(fixed_content)
            next_file = current_file.replace('.yaml', '-fixed.yaml')
            with open(next_file, 'w', encoding='utf-8') as f:
                f.write(fixed_content)
            current_file = next_file
            print_success(f"Fixed: {current_file}")
        except:
            print_warning("Still has errors, continuing...")
    
    except Exception as e:
        print_warning(f"Syntax fixer error: {e}")
    
    # Step 4: Validate fixed spec
    print_step(4, total_steps, "Validating fixed spec")
    valid, message = validate_yaml_file(current_file)
    if valid:
        print_success(message)
    else:
        print_error(f"Still invalid: {message}")
        print_warning("Attempting to continue anyway...")
    
    # Step 5: Add security enhancements (inline)
    print_step(5, total_steps, "Adding security enhancements")
    
    try:
        with open(current_file, 'r', encoding='utf-8') as f:
            spec = yaml.safe_load(f)
        
        # Add additionalProperties: false to all schemas
        if 'components' in spec and 'schemas' in spec['components']:
            for schema_name, schema_def in spec['components']['schemas'].items():
                if isinstance(schema_def, dict) and schema_def.get('type') == 'object':
                    if 'additionalProperties' not in schema_def:
                        schema_def['additionalProperties'] = False
        
        # Add patterns and maxLength to strings
        if 'components' in spec and 'schemas' in spec['components']:
            for schema_name, schema_def in spec['components']['schemas'].items():
                if isinstance(schema_def, dict) and 'properties' in schema_def:
                    for prop_name, prop_def in schema_def['properties'].items():
                        if isinstance(prop_def, dict) and prop_def.get('type') == 'string':
                            if 'maxLength' not in prop_def:
                                if 'id' in prop_name.lower():
                                    prop_def['maxLength'] = 100
                                elif 'code' in prop_name.lower():
                                    prop_def['maxLength'] = 50
                                elif 'message' in prop_name.lower():
                                    prop_def['maxLength'] = 500
                                else:
                                    prop_def['maxLength'] = 500
        
        next_file = current_file.replace('.yaml', '-secured.yaml')
        with open(next_file, 'w', encoding='utf-8') as f:
            yaml.dump(spec, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
        
        current_file = next_file
        print_success(f"Secured: {current_file}")
    
    except Exception as e:
        print_warning(f"Security enhancer error: {e}")
    
    # Step 6: Final validation
    print_step(6, total_steps, "Final validation")
    valid, message = validate_yaml_file(current_file)
    if valid:
        print_success(message)
    else:
        print_error(f"Final validation failed: {message}")
        return False
    
    # Step 7: Summary
    print_step(7, total_steps, "Complete!")
    
    print_header("Pipeline Complete!")
    print(f"\nFinal Output: {current_file}")
    print("\nNext Steps:")
    print(f"  1. Open {current_file} in VSCode")
    print(f"  2. Right-click -> '42Crunch: Security Audit'")
    print(f"  3. Expected Score: 80-90/100")
    print(f"  4. Quality Gates: Should PASS\n")
    
    return True

def main():
    if len(sys.argv) < 2:
        print("API Spec Generation and Fixing Pipeline")
        print("=" * 70)
        print()
        print("Usage: python fix_all.py <prompt.txt>")
        print()
        print("This script:")
        print("  - Generates API spec from prompt")
        print("  - Fixes YAML syntax errors")
        print("  - Adds security best practices")
        print("  - Validates final output")
        print()
        print("Example:")
        print("  python fix_all.py prompt.txt")
        print()
        sys.exit(1)
    
    prompt_file = sys.argv[1]
    success = fix_all(prompt_file)
    
    if success:
        print("\nSUCCESS! Your API spec is ready.\n")
        sys.exit(0)
    else:
        print("\nFAILED! Check errors above.\n")
        sys.exit(1)

if __name__ == '__main__':
    main()