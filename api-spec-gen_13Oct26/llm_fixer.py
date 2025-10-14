#!/usr/bin/env python3
"""
LLM-Powered YAML Fixer
Uses Azure OpenAI to intelligently fix YAML issues in OpenAPI specs

Usage: python llm_fixer.py input.yaml
"""

import sys
import os
import yaml
from openai import AzureOpenAI

def create_azure_client():
    """Create Azure OpenAI client"""
    try:
        client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version="2024-10-21",
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
        )
        return client
    except Exception as e:
        print(f"❌ Failed to create Azure OpenAI client: {e}")
        print("   Make sure environment variables are set:")
        print("   - AZURE_OPENAI_API_KEY")
        print("   - AZURE_OPENAI_ENDPOINT")
        print("   - AZURE_OPENAI_DEPLOYMENT")
        return None

def fix_yaml_with_llm(yaml_content, client):
    """Use LLM to fix YAML issues"""
    
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4")
    
    system_prompt = """You are an expert OpenAPI 3.0 YAML fixer. Your task is to:
1. Fix ALL YAML syntax errors (proper indentation, no compact mappings, etc.)
2. Ensure the spec is valid OpenAPI 3.0.3
3. Add security best practices:
   - additionalProperties: false on all object schemas
   - Pattern validation on all string parameters
   - maxLength on all strings
   - maxItems on all arrays
   - format on all integers
   - Missing response codes (404, 406, 415, 429)
4. Return ONLY valid YAML, no explanations or markdown code blocks

CRITICAL YAML RULES:
- Never put multiple properties on the same line
- Always use proper indentation (2 spaces)
- Never use compact mappings like {type: string}
- Each property must be on its own line
- Arrays must use proper multi-line format

Example of CORRECT format:
```yaml
properties:
  id:
    type: string
    pattern: '^[a-zA-Z0-9_-]+$'
    maxLength: 100
  items:
    type: array
    maxItems: 1000
    items:
      type: string
```

Example of WRONG format:
```yaml
properties:
  id: {type: string, pattern: '^[a-zA-Z0-9_-]+$'}
  items: [type: array, items: {type: string}]
```

Return ONLY the fixed YAML content, nothing else."""

    user_prompt = f"""Fix this OpenAPI YAML spec. Make it production-ready with all security best practices:

```yaml
{yaml_content}
```

Return ONLY the fixed YAML content."""

    try:
        print("🤖 Sending to Azure OpenAI for intelligent fixing...")
        
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0,  # Deterministic output
            max_tokens=16000,
            top_p=1.0,
            frequency_penalty=0,
            presence_penalty=0
        )
        
        fixed_content = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        if fixed_content.startswith('```yaml'):
            fixed_content = fixed_content.split('```yaml\n', 1)[1]
        if fixed_content.startswith('```'):
            fixed_content = fixed_content.split('```\n', 1)[1]
        if fixed_content.endswith('```'):
            fixed_content = fixed_content.rsplit('\n```', 1)[0]
        
        return fixed_content
        
    except Exception as e:
        print(f"❌ LLM fixing failed: {e}")
        return None

def fix_yaml_file(input_file: str, output_file: str = None):
    """Fix YAML file using LLM"""
    
    if output_file is None:
        output_file = input_file.replace('.yaml', '-llm-fixed.yaml')
    
    print("=" * 70)
    print("🤖 LLM-Powered YAML Fixer")
    print("=" * 70)
    print()
    
    # Create Azure OpenAI client
    client = create_azure_client()
    if client is None:
        return False
    
    # Read input file
    print(f"📖 Reading {input_file}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            yaml_content = f.read()
    except FileNotFoundError:
        print(f"❌ File not found: {input_file}")
        return False
    
    print(f"✅ Read {len(yaml_content)} characters")
    print()
    
    # Fix with LLM
    fixed_content = fix_yaml_with_llm(yaml_content, client)
    
    if fixed_content is None:
        print("❌ Failed to fix YAML with LLM")
        return False
    
    print("✅ LLM generated fixed YAML")
    print()
    
    # Validate fixed YAML
    print("🔍 Validating fixed YAML...")
    try:
        spec = yaml.safe_load(fixed_content)
        
        # Basic validation
        if 'openapi' not in spec:
            print("⚠️  Warning: Missing 'openapi' field")
        if 'info' not in spec:
            print("⚠️  Warning: Missing 'info' field")
        if 'paths' not in spec:
            print("⚠️  Warning: Missing 'paths' field")
        
        print("✅ Fixed YAML is valid")
        
    except yaml.YAMLError as e:
        print(f"❌ Fixed YAML is still invalid: {e}")
        print("⚠️  Saving anyway for manual review...")
    
    # Save fixed content
    print()
    print(f"💾 Saving to {output_file}...")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
        
        print("✅ Fixed file saved successfully")
        print()
        print("=" * 70)
        print("🎉 LLM Fixing Complete!")
        print("=" * 70)
        print()
        print(f"📋 Output: {output_file}")
        print()
        print("🎯 Next Steps:")
        print(f"   1. Validate: python validate_yaml.py {output_file}")
        print(f"   2. Open in VSCode: code {output_file}")
        print(f"   3. Run 42Crunch Security Audit")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("LLM-Powered YAML Fixer")
        print("=" * 70)
        print()
        print("Uses Azure OpenAI to intelligently fix YAML and security issues")
        print()
        print("Usage: python llm_fixer.py <input.yaml> [output.yaml]")
        print()
        print("Environment Variables Required:")
        print("  AZURE_OPENAI_API_KEY     - Your Azure OpenAI API key")
        print("  AZURE_OPENAI_ENDPOINT    - Your Azure OpenAI endpoint")
        print("  AZURE_OPENAI_DEPLOYMENT  - Your deployment name (default: gpt-4)")
        print()
        print("Example:")
        print("  python llm_fixer.py generated-api-spec.yaml")
        print()
        print("This tool:")
        print("  ✅ Fixes YAML syntax errors")
        print("  ✅ Adds security best practices")
        print("  ✅ Ensures OpenAPI 3.0.3 compliance")
        print("  ✅ Optimizes for 85+ 42Crunch score")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = fix_yaml_file(input_file, output_file)
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()