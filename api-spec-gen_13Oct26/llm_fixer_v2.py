#!/usr/bin/env python3
"""
Improved LLM-Powered YAML Fixer
Uses Azure OpenAI with strict formatting instructions to fix YAML issues

Usage: python llm_fixer_v2.py input.yaml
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
    """Use LLM to fix YAML issues with strict formatting rules"""
    
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4")
    
    system_prompt = """You are an expert OpenAPI 3.0 YAML generator. You MUST follow these rules EXACTLY:

🚨 CRITICAL FORMATTING RULES (MANDATORY):

1. USE BLOCK STYLE ONLY - NEVER use flow style (inline {})
2. ONE PROPERTY PER LINE - NEVER put multiple properties on same line
3. PROPER INDENTATION - Always use 2 spaces per level
4. NO INLINE OBJECTS - Each object property on its own line

❌ WRONG (NEVER DO THIS):
```yaml
pattern: '^[a-z]+$' maxLength: 100  # Multiple properties on one line
properties: {id: {type: string}}    # Flow style with curly braces
title: type: string example: Hi     # Multiple colons on one line
```

✅ CORRECT (ALWAYS DO THIS):
```yaml
pattern: '^[a-z]+$'
maxLength: 100
properties:
  id:
    type: string
title:
  type: string
  example: Hi
```

SECURITY REQUIREMENTS:
- additionalProperties: false on ALL object schemas
- pattern on ALL string fields (request AND response)
- maxLength on ALL strings
- maxItems on ALL arrays  
- format on ALL integers
- Add response codes: 404, 406, 415, 429

PATTERN EXAMPLES:
- IDs: '^[a-zA-Z0-9_-]+$'
- General text: '^[\\w\\s\\-\\.,!?()]+$'
- Content with newlines: '^[\\w\\s\\-\\.,!?()\\n\\r]+$'
- Error codes: '^[a-z_]+$'

COMPLETE EXAMPLE (use as template):
```yaml
components:
  schemas:
    Prompt:
      type: object
      description: A prompt resource
      properties:
        id:
          type: string
          description: Unique identifier
          pattern: '^[a-zA-Z0-9_-]+$'
          minLength: 1
          maxLength: 100
          example: prmpt_123
        title:
          type: string
          description: Prompt title
          pattern: '^[\\w\\s\\-\\.,!?()]+$'
          minLength: 1
          maxLength: 200
          example: Greeting
        content:
          type: string
          description: Prompt content
          pattern: '^[\\w\\s\\-\\.,!?()\\n\\r]+$'
          minLength: 1
          maxLength: 5000
          example: Hello, how can I help you?
        createdAt:
          type: string
          format: date-time
          description: Creation timestamp
          pattern: '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$'
          example: '2024-06-01T12:00:00Z'
      required:
        - id
        - title
        - content
        - createdAt
      additionalProperties: false
```

RESPONSE FORMAT:
- Return ONLY valid YAML
- NO markdown code blocks (no ```)
- NO explanations or comments
- Start directly with "openapi: 3.0.3"

Now fix the provided YAML following ALL these rules."""

    user_prompt = f"""Fix this OpenAPI YAML spec. Follow ALL formatting rules EXACTLY:

{yaml_content}

Return ONLY the fixed YAML. Start with "openapi: 3.0.3"."""

    try:
        print("🤖 Sending to Azure OpenAI...")
        print("   Using strict block-style formatting rules...")
        
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0,  # Deterministic
            max_tokens=16000,
            top_p=1.0,
            frequency_penalty=0,
            presence_penalty=0
        )
        
        fixed_content = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        if '```yaml' in fixed_content:
            fixed_content = fixed_content.split('```yaml\n', 1)[1]
            fixed_content = fixed_content.rsplit('\n```', 1)[0]
        elif '```' in fixed_content:
            fixed_content = fixed_content.split('```\n', 1)[1]
            fixed_content = fixed_content.rsplit('\n```', 1)[0]
        
        return fixed_content.strip()
        
    except Exception as e:
        print(f"❌ LLM fixing failed: {e}")
        return None

def fix_yaml_file(input_file: str, output_file: str = None):
    """Fix YAML file using improved LLM"""
    
    if output_file is None:
        output_file = input_file.replace('.yaml', '-llm-fixed-v2.yaml')
    
    print("=" * 70)
    print("🤖 Improved LLM-Powered YAML Fixer v2")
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
    print("🔧 Fixing with Azure OpenAI (using strict formatting rules)...")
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
        errors = []
        if 'openapi' not in spec:
            errors.append("Missing 'openapi' field")
        if 'info' not in spec:
            errors.append("Missing 'info' field")
        if 'paths' not in spec:
            errors.append("Missing 'paths' field")
        
        if errors:
            print("⚠️  Validation warnings:")
            for error in errors:
                print(f"   - {error}")
        else:
            print("✅ Fixed YAML is valid!")
            
            # Count improvements
            paths_count = len(spec.get('paths', {}))
            schemas_count = len(spec.get('components', {}).get('schemas', {}))
            print(f"\n📊 Structure:")
            print(f"   - Paths: {paths_count}")
            print(f"   - Schemas: {schemas_count}")
        
    except yaml.YAMLError as e:
        print(f"❌ Fixed YAML is still invalid:")
        print(f"   {e}")
        print("\n⚠️  Saving anyway for manual review...")
    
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
        print(f"   2. If still errors, try: python advanced_yaml_fixer.py {output_file}")
        print(f"   3. Then: python security_enhancer.py <corrected-file>")
        print(f"   4. Open in VSCode and run 42Crunch audit")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Improved LLM-Powered YAML Fixer v2")
        print("=" * 70)
        print()
        print("Uses Azure OpenAI with STRICT formatting rules")
        print()
        print("Usage: python llm_fixer_v2.py <input.yaml> [output.yaml]")
        print()
        print("Environment Variables Required:")
        print("  AZURE_OPENAI_API_KEY     - Your Azure OpenAI API key")
        print("  AZURE_OPENAI_ENDPOINT    - Your Azure OpenAI endpoint")
        print("  AZURE_OPENAI_DEPLOYMENT  - Your deployment name")
        print()
        print("Example:")
        print("  python llm_fixer_v2.py generated-api-spec.yaml")
        print()
        print("Improvements in v2:")
        print("  ✅ Strict block-style YAML enforcement")
        print("  ✅ No flow/inline mappings allowed")
        print("  ✅ Better pattern examples")
        print("  ✅ Complete schema templates")
        print()
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = fix_yaml_file(input_file, output_file)
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()