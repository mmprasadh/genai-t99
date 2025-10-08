#!/usr/bin/env python3
"""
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
        print("export AZURE_OPENAI_API_KEY='8LqqDVA10dsmi9Q31PaEhKbHTiMCABlSsV3E2Jt8Md7I0FsYP22EJQQJ99BIAC5RqLJXJ3w3AAABACOG2fW1'")
        print("export AZURE_OPENAI_ENDPOINT='https://aoai-apispec-r1.openai.azure.com'")
        print("export AZURE_OPENAI_DEPLOYMENT='gpt-4.1-apim'")
        sys.exit(1)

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
Return ONLY valid YAML - no explanations, no markdown formatting, no code blocks."""

    user_prompt = f"""Create a complete OpenAPI 3.0.3 specification for:

{requirements}

Requirements:
- Use OpenAPI 3.0.3
- Include proper authentication (API Key + OAuth2)
- Add comprehensive error responses
- Include request/response schemas
- Add examples (no sensitive data)
- Follow REST best practices
- Include proper descriptions

Return only the YAML specification."""

    print("🤖 Generating API specification with Azure OpenAI...")
    
    try:
        response = client.chat.completions.create(
            model=os.environ['AZURE_OPENAI_DEPLOYMENT'],
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2,
            max_tokens=8000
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
    
    # Validate it's actually YAML
    try:
        import yaml
        yaml.safe_load(spec_yaml)
    except Exception as e:
        print(f"⚠️  Generated content may not be valid YAML: {e}")
        print("Saving anyway - please review the output file")
    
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
    
    # ...Print the environment variables...
    print("✅ Environment variables set")
    print(f"AZURE_OPENAI_ENDPOINT: {os.environ.get('AZURE_OPENAI_ENDPOINT')}")
    print(f"AZURE_OPENAI_DEPLOYMENT: {os.environ.get('AZURE_OPENAI_DEPLOYMENT')}")
    # ...Print the environment variables... 
    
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