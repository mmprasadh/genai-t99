#!/usr/bin/env python3
"""
Prasadh:
Simple API Spec Generator using Azure OpenAI
Usage: python generate_api_spec.py "Your API requirements here"

Compatible with Python 3.9-3.13
"""

import os
import sys

def check_dependencies():
    """Check and install required dependencies"""
    try:
        import openai
        print(f"✅ OpenAI library version: {openai.__version__}")
    except ImportError:
        print("❌ OpenAI library not installed")
        print("Installing... please wait")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "openai"])
        import openai
        print(f"✅ OpenAI library installed: {openai.__version__}")
    
    try:
        import yaml
    except ImportError:
        print("Installing pyyaml...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyyaml"])

def check_environment():
    """Check if required environment variables are set"""
    required = ['AZURE_OPENAI_API_KEY', 'AZURE_OPENAI_ENDPOINT', 'AZURE_OPENAI_DEPLOYMENT']
    missing = [var for var in required if not os.getenv(var)]
    
    if missing:
        print("❌ Missing required environment variables:")
        for var in missing:
            print(f"   {var}")
        print("\nSet them with:")
        print("export AZURE_OPENAI_API_KEY='your-api-key'")
        print("export AZURE_OPENAI_ENDPOINT='https://your-endpoint.openai.azure.com'")
        print("export AZURE_OPENAI_DEPLOYMENT='gpt-4'")
        sys.exit(1)

def validate_and_fix_yaml(yaml_content: str) -> str:
    """Validate YAML and fix common duplicate issues"""
    import yaml
    
    try:
        # Parse the YAML
        spec = yaml.safe_load(yaml_content)
        
        # Check for duplicate keys in components/schemas
        if 'components' in spec and 'schemas' in spec['components']:
            schemas = spec['components']['schemas']
            schema_names = list(schemas.keys())
            
            # Check for duplicates
            seen = set()
            duplicates = set()
            for name in schema_names:
                if name in seen:
                    duplicates.add(name)
                seen.add(name)
            
            if duplicates:
                print(f"⚠️  Found duplicate schemas: {', '.join(duplicates)}")
                print("🔧 Removing duplicates (keeping first occurrence)...")
                
                # Remove duplicates by reconstructing
                unique_schemas = {}
                for name in schema_names:
                    if name not in unique_schemas:
                        unique_schemas[name] = schemas[name]
                
                spec['components']['schemas'] = unique_schemas
        
        # Check for duplicate keys in components/responses
        if 'components' in spec and 'responses' in spec['components']:
            responses = spec['components']['responses']
            response_names = list(responses.keys())
            
            seen = set()
            duplicates = set()
            for name in response_names:
                if name in seen:
                    duplicates.add(name)
                seen.add(name)
            
            if duplicates:
                print(f"⚠️  Found duplicate responses: {', '.join(duplicates)}")
                print("🔧 Removing duplicates (keeping first occurrence)...")
                
                unique_responses = {}
                for name in response_names:
                    if name not in unique_responses:
                        unique_responses[name] = responses[name]
                
                spec['components']['responses'] = unique_responses
        
        # Re-serialize to YAML
        fixed_yaml = yaml.dump(spec, default_flow_style=False, sort_keys=False, allow_unicode=True)
        print("✅ YAML validated and duplicates removed")
        return fixed_yaml
        
    except yaml.YAMLError as e:
        print(f"⚠️  YAML validation error: {e}")
        print("Returning original content - please review manually")
        return yaml_content

def generate_spec(requirements: str, output_file: str = "generated-api-spec.yaml"):
    """Generate OpenAPI spec from requirements"""
    try:
        from openai import AzureOpenAI
    except ImportError as e:
        print(f"❌ Error importing OpenAI: {e}")
        print("Trying to fix dependencies...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "openai", "httpx"])
        from openai import AzureOpenAI
    
    try:
        client = AzureOpenAI(
            api_key=os.environ['AZURE_OPENAI_API_KEY'],
            azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
            api_version=os.getenv('AZURE_OPENAI_API_VERSION', '2024-10-21')
        )
    except TypeError as e:
        print(f"❌ OpenAI client initialization error: {e}")
        print("\nThis is likely a version compatibility issue.")
        print("Trying to fix by updating dependencies...")
        import subprocess
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "--upgrade", "openai==1.12.0", "httpx==0.24.1"
        ])
        print("\n✅ Dependencies updated. Please run the script again.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("\nPlease check your environment variables and try again.")
        sys.exit(1)
    
    system_prompt = """You are an expert API architect. Generate complete OpenAPI 3.0.3 specifications.

CRITICAL REQUIREMENTS:
- Return ONLY valid YAML - no explanations, no markdown formatting, no code blocks
- NO DUPLICATE KEYS - each schema, response, and component must have a unique name
- Use proper YAML indentation (2 spaces)
- Ensure all references ($ref) point to defined components
- Follow OpenAPI 3.0.3 specification exactly

YAML FORMATTING RULES (STRICTLY ENFORCED):
- NEVER use inline objects: {type: string} - always use multi-line format
- NEVER use inline arrays with keys: [type: string] - always use multi-line format
- NEVER use compact mappings with nested keys
- Always use proper multi-line YAML syntax
- Each key-value pair must be on its own line
- Arrays must use dash (-) syntax on separate lines
- Consistent 2-space indentation throughout"""

    user_prompt = f"""Create a complete OpenAPI 3.0.3 specification for:

{requirements}

Requirements:
- Use OpenAPI 3.0.3 format
- Include proper authentication (API Key + OAuth2)
- Add comprehensive error responses (400, 401, 403, 404, 409, 500)
- Include request/response schemas in components/schemas section
- Add realistic examples (no sensitive data)
- Follow REST best practices
- Include proper descriptions for all endpoints
- IMPORTANT: Ensure NO DUPLICATE schema names or response names
- Define Error schema once in components/schemas
- Define all error responses once in components/responses

YAML FORMATTING - CRITICAL:
Use proper multi-line YAML format. Examples:

CORRECT:
  schema:
    type: object
    properties:
      id:
        type: string

  scopes:
    - read:data
    - write:data

INCORRECT (DO NOT USE):
  schema: {{type: object}}
  items: [type: string]
  scopes: [read:data, write:data]

Return only the YAML specification with proper multi-line formatting."""

    print("🤖 Generating API specification with Azure OpenAI...")
    
    try:
        response = client.chat.completions.create(
            model=os.environ['AZURE_OPENAI_DEPLOYMENT'],
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            #temperature=0,
            #max_tokens=16000
            temperature=0,  # Same input = same output
            max_tokens=16000,  # More comprehensive specs
            top_p=1.0,
            frequency_penalty=0,
            presence_penalty=0
        )
    except Exception as e:
        print(f"❌ API call failed: {e}")
        print("\nPlease verify:")
        print("  1. Your API key is valid")
        print("  2. Your endpoint is correct")
        print("  3. Your deployment name is correct")
        print("  4. You have sufficient quota")
        sys.exit(1)
    
    spec_yaml = response.choices[0].message.content.strip()
    
    # Clean up any markdown artifacts
    if spec_yaml.startswith('```'):
        lines = spec_yaml.split('\n')
        spec_yaml = '\n'.join(lines[1:-1]) if len(lines) > 2 else spec_yaml
        spec_yaml = spec_yaml.replace('```yaml', '').replace('```', '').strip()
    
    # Validate and fix YAML
    print("🔍 Validating YAML structure...")
    spec_yaml = validate_and_fix_yaml(spec_yaml)
    
    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(spec_yaml)
    
    print(f"✅ API specification generated: {output_file}")
    print("\n📋 Next steps:")
    print(f"  1. Open in VSCode: code {output_file}")
    print("  2. Right-click → '42Crunch: Security Audit'")
    print("  3. Export report as JSON (42c-audit.json)")
    print(f"  4. Run: python autofix_from_vscode_report.py {output_file} 42c-audit.json")
    
    return output_file

def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Generate OpenAPI specifications using Azure OpenAI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python generate_api_spec.py "Banking API with accounts and transactions"
  python generate_api_spec.py "E-commerce API" -o ecommerce-spec.yaml
  python generate_api_spec.py --prompt-file requirements.txt

Environment Variables:
  AZURE_OPENAI_API_KEY      - Your Azure OpenAI API key
  AZURE_OPENAI_ENDPOINT     - Your Azure OpenAI endpoint
  AZURE_OPENAI_DEPLOYMENT   - Your deployment name (e.g., gpt-4)
        '''
    )
    
    parser.add_argument('requirements', nargs='?', help='API requirements description')
    parser.add_argument('-o', '--output', default='generated-api-spec.yaml', help='Output file path')
    parser.add_argument('--prompt-file', help='Read requirements from file')
    parser.add_argument('--check-deps', action='store_true', help='Check and install dependencies')
    
    args = parser.parse_args()
    
    # Check dependencies if requested
    if args.check_deps:
        print("🔍 Checking dependencies...")
        check_dependencies()
        print("✅ All dependencies are installed")
        return
    
    # Check environment
    print("🔍 Checking environment...")
    check_environment()
    print("✅ Environment variables set")
    print(f"AZURE_OPENAI_ENDPOINT: {os.environ.get('AZURE_OPENAI_ENDPOINT')}")
    print(f"AZURE_OPENAI_DEPLOYMENT: {os.environ.get('AZURE_OPENAI_DEPLOYMENT')}")
    
    # Check dependencies
    check_dependencies()
    
    # Get requirements
    if args.prompt_file:
        try:
            with open(args.prompt_file, 'r') as f:
                requirements = f.read().strip()
        except FileNotFoundError:
            print(f"❌ File not found: {args.prompt_file}")
            sys.exit(1)
    elif args.requirements:
        requirements = args.requirements
    else:
        print("❌ No requirements provided. Use either:")
        print('  python generate_api_spec.py "Your requirements"')
        print("  python generate_api_spec.py --prompt-file requirements.txt")
        sys.exit(1)
    
    # Generate spec
    generate_spec(requirements, args.output)

if __name__ == '__main__':
    main()