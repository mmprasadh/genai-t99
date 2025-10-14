#!/usr/bin/env python3
"""
Diagnostic script to check OpenAI library compatibility
Helps identify and fix version conflicts
"""

import sys
import os

def print_section(title):
    """Print formatted section header"""
    print("\n" + "="*61)
    print(f"  {title}")
    print("="*60)

def check_python_version():
    """Check Python version"""
    print_section("Python Version")
    version = sys.version_info
    print(f"Python: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor == 13:
        print("⚠️  Python 3.13 detected - may have compatibility issues")
        print("   Recommended: Python 3.11 or 3.12")
        return False
    elif version.major == 3 and version.minor >= 9:
        print("✅ Python version compatible")
        return True
    else:
        print("❌ Python version too old (need 3.9+)")
        return False

def check_openai_library():
    """Check OpenAI library installation and version"""
    print_section("OpenAI Library")
    try:
        import openai
        print(f"✅ OpenAI library installed: {openai.__version__}")
        
        # Check version
        version_parts = openai.__version__.split('.')
        major = int(version_parts[0])
        
        if major >= 1:
            print("✅ Version is compatible (1.0+)")
            return True
        else:
            print(f"⚠️  Old version detected: {openai.__version__}")
            print("   Recommended: 1.10.0 or higher")
            return False
    except ImportError:
        print("❌ OpenAI library not installed")
        print("   Install with: pip install openai")
        return False
    except Exception as e:
        print(f"⚠️  Error checking OpenAI: {e}")
        return False

def check_httpx_library():
    """Check httpx library"""
    print_section("httpx Library")
    try:
        import httpx
        print(f"✅ httpx library installed: {httpx.__version__}")
        
        # Check for compatibility
        version_parts = httpx.__version__.split('.')
        major = int(version_parts[0])
        minor = int(version_parts[1]) if len(version_parts) > 1 else 0
        
        if major == 0 and minor >= 24:
            print("✅ httpx version compatible")
            return True
        else:
            print(f"⚠️  httpx version may be incompatible: {httpx.__version__}")
            print("   Recommended: 0.24.1 or higher")
            return False
    except ImportError:
        print("❌ httpx library not installed")
        print("   Install with: pip install httpx")
        return False

def check_yaml_library():
    """Check PyYAML library"""
    print_section("PyYAML Library")
    try:
        import yaml
        print(f"✅ PyYAML installed: {yaml.__version__}")
        return True
    except ImportError:
        print("❌ PyYAML not installed")
        print("   Install with: pip install pyyaml")
        return False

def check_environment_variables():
    """Check Azure OpenAI environment variables"""
    print_section("Environment Variables")
    
    required_vars = {
        'AZURE_OPENAI_API_KEY': 'Your Azure OpenAI API key',
        'AZURE_OPENAI_ENDPOINT': 'Your Azure OpenAI endpoint URL',
        'AZURE_OPENAI_DEPLOYMENT': 'Your deployment name'
    }
    
    all_set = True
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value:
            # Show partial value for security
            if 'KEY' in var:
                display = f"{value[:8]}..." if len(value) > 8 else "***"
            else:
                display = value
            print(f"✅ {var}: {display}")
        else:
            print(f"❌ {var}: NOT SET")
            print(f"   Description: {description}")
            all_set = False
    
    return all_set

def test_openai_client():
    """Try to create OpenAI client"""
    print_section("OpenAI Client Test")
    
    if not os.getenv('AZURE_OPENAI_API_KEY'):
        print("⚠️  Skipping client test - environment variables not set")
        return False
    
    try:
        from openai import AzureOpenAI
        print("✅ AzureOpenAI class imported successfully")
        
        try:
            client = AzureOpenAI(
                api_key=os.environ['AZURE_OPENAI_API_KEY'],
                azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
                api_version=os.getenv('AZURE_OPENAI_API_VERSION', '2024-10-21')
            )
            print("✅ OpenAI client created successfully!")
            print("   Your setup is working correctly!")
            return True
        except TypeError as e:
            print(f"❌ Client creation failed: {e}")
            print("\n🔧 FIX: This is the 'proxies' error")
            print("   Run this command:")
            print("   pip install --upgrade openai==1.12.0 httpx==0.24.1")
            return False
        except Exception as e:
            print(f"❌ Client creation failed: {e}")
            return False
    except ImportError as e:
        print(f"❌ Cannot import AzureOpenAI: {e}")
        return False

def provide_recommendations(results):
    """Provide fix recommendations based on test results"""
    print_section("Recommendations")
    
    python_ok, openai_ok, httpx_ok, yaml_ok, env_ok, client_ok = results
    
    if all(results):
        print("🎉 All checks passed! Your setup is ready to use.")
        return
    
    print("🔧 Issues found. Here's how to fix them:\n")
    
    if not python_ok:
        print("1. Python Version Issue:")
        print("   - Install Python 3.11 or 3.12:")
        print("     brew install python@3.11")
        print("   - Create virtual environment:")
        print("     python3.11 -m venv venv")
        print("     source venv/bin/activate")
        print()
    
    if not openai_ok or not httpx_ok or not client_ok:
        print("2. Library Version Issues:")
        print("   Run these commands in order:")
        print("   pip uninstall openai httpx -y")
        print("   pip install openai==1.12.0 httpx==0.24.1")
        print()
    
    if not yaml_ok:
        print("3. PyYAML Missing:")
        print("   pip install pyyaml")
        print()
    
    if not env_ok:
        print("4. Environment Variables:")
        print("   Add these to your ~/.zshrc or ~/.bash_profile:")
        print("   export AZURE_OPENAI_API_KEY='your-key'")
        print("   export AZURE_OPENAI_ENDPOINT='https://your-resource.openai.azure.com'")
        print("   export AZURE_OPENAI_DEPLOYMENT='your-deployment'")
        print()
        print("   Then reload: source ~/.zshrc")
        print()
    
    print("\n📋 Quick Fix Command:")
    print("pip install --upgrade openai==1.12.0 httpx==0.24.1 pyyaml")

def main():
    """Run all diagnostics"""
    print("🔍 OpenAI Library Diagnostic Tool")
    print("=" * 60)
    
    results = []
    results.append(check_python_version())
    results.append(check_openai_library())
    results.append(check_httpx_library())
    results.append(check_yaml_library())
    results.append(check_environment_variables())
    results.append(test_openai_client())
    
    provide_recommendations(results)
    
    print("\n" + "="*60)
    if all(results):
        print("✅ DIAGNOSIS: System is ready to use!")
    else:
        print("⚠️  DIAGNOSIS: Issues found - see recommendations above")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()
# EOF