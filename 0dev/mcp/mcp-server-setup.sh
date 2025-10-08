#!/bin/bash
# mcp-server-setup.sh
# Setup and run the MCP server for Use Case 1

set -euo pipefail

echo "🚀 Setting up MCP Server for GenAI API Lifecycle"
echo "================================================"

# Step 1: Setup MCP Environment
echo "📦 Step 1: Setting up MCP environment..."
cd mcp

# Create Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Step 2: Configure Environment Variables
echo "⚙️ Step 2: Configuring environment variables..."

# Check if we have the testing environment
if [ -f "../.env.testing" ]; then
    echo "Loading testing environment..."
    source ../.env.testing
else
    echo "⚠️ Testing environment not found. Please run:"
    echo "   cd ../testing && ./setup-testing-environment.sh"
    exit 1
fi

# Load function endpoints if available
if [ -f "../testing/.endpoints" ]; then
    source ../testing/.endpoints
    echo "✅ Function endpoints loaded"
else
    echo "⚠️ Function endpoints not found. MCP will work but with limited functionality."
fi

# Set additional MCP-specific variables
export MCP_PORT="${MCP_PORT:-8000}"
export MCP_HOST="${MCP_HOST:-localhost}"

# Step 3: Test Azure Function Access
echo "🧪 Step 3: Testing Azure Function access..."
if [ -n "${GEN_FUNC_URL:-}" ] && [ -n "${GEN_FUNC_CODE:-}" ]; then
    echo "Testing API generation function..."
    curl -s -X POST "${GEN_FUNC_URL}?code=${GEN_FUNC_CODE}" \
        -H "Content-Type: application/json" \
        -d '{"prompt_override": "Simple test API", "use_azure_openai": true, "use_42crunch": false}' \
        | jq '.info.title // "Test successful"' || echo "Function test failed"
else
    echo "⚠️ Function endpoints not configured. MCP will run in limited mode."
fi

# Step 4: Create Enhanced MCP Server Configuration
echo "📝 Step 4: Creating enhanced MCP server..."

cat > mcp_server_enhanced.py << 'EOF'
#!/usr/bin/env python3
"""
Enhanced MCP Server for GenAI API Lifecycle
Supports Use Case 1: Secure API Generation with 42Crunch
"""
import os
import json
import yaml
import requests
import subprocess
import tempfile
from pathlib import Path
from fastmcp import FastMCP, tool

# Initialize MCP server
mcp = FastMCP("GenAI API Lifecycle with 42Crunch")

@tool
def generate_openapi_secure(
    prompt: str, 
    use_azure_openai: bool = True,
    use_42crunch: bool = True,
    target_score: int = 80,
    max_iterations: int = 3
) -> dict:
    """
    Generate secure OpenAPI specification with 42Crunch integration
    
    Args:
        prompt: Description of the API to generate
        use_azure_openai: Use Azure OpenAI for generation
        use_42crunch: Enable 42Crunch security analysis
        target_score: Target security score (default: 80)
        max_iterations: Maximum correction iterations
        
    Returns:
        dict: Generated spec with security analysis
    """
    try:
        # Get function URL and code from environment
        func_url = os.getenv('GEN_FUNC_URL')
        func_code = os.getenv('GEN_FUNC_CODE')
        
        if not func_url or not func_code:
            return {
                "error": "Azure Function not configured. Please set GEN_FUNC_URL and GEN_FUNC_CODE",
                "suggestion": "Run testing/quick-deploy-functions.sh first"
            }
        
        # Call Azure Function with 42Crunch integration
        payload = {
            "prompt_override": prompt,
            "use_azure_openai": use_azure_openai,
            "use_42crunch": use_42crunch,
            "target_score": target_score,
            "max_crunch_iterations": max_iterations
        }
        
        response = requests.post(
            f"{func_url}?code={func_code}",
            json=payload,
            timeout=180  # 3 minutes timeout
        )
        response.raise_for_status()
        
        result = response.json()
        
        # Add workflow information
        if use_42crunch and "final_score" in result:
            result["workflow_info"] = {
                "security_enhanced": True,
                "target_achieved": result.get("final_score", 0) >= target_score,
                "next_steps": [
                    "Review the generated specification",
                    "Test with VS Code 42Crunch extension for additional insights",
                    "Generate documentation using generate_docs tool"
                ]
            }
        
        return result
        
    except requests.RequestException as e:
        return {"error": f"Azure Function call failed: {str(e)}"}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}

@tool
def analyze_spec_with_42crunch(spec_path: str) -> dict:
    """
    Analyze OpenAPI specification using 42Crunch CLI
    
    Args:
        spec_path: Path to OpenAPI specification file
        
    Returns:
        dict: Security analysis results
    """
    try:
        # Check if 42Crunch CLI is available
        try:
            subprocess.run(["42c", "--version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            return {
                "error": "42Crunch CLI not found",
                "installation": "npm install -g @42crunch/api-security-audit",
                "alternative": "Use VS Code 42Crunch extension instead"
            }
        
        # Create temporary output file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as temp_output:
            temp_output_path = temp_output.name
        
        try:
            # Run 42Crunch audit
            result = subprocess.run([
                "42c", "audit",
                "--format", "json",
                "--output-file", temp_output_path,
                spec_path
            ], capture_output=True, text=True, timeout=120)
            
            # Read results
            if os.path.exists(temp_output_path):
                with open(temp_output_path, 'r') as f:
                    audit_results = json.load(f)
                
                # Add summary information
                audit_results["summary"] = {
                    "score": audit_results.get("score", 0),
                    "critical_issues": len([i for i in audit_results.get("issues", []) if i.get("severity") == "CRITICAL"]),
                    "high_issues": len([i for i in audit_results.get("issues", []) if i.get("severity") == "HIGH"]),
                    "recommendations": [
                        "Address critical and high severity issues first",
                        "Use autofix_from_reports.py for automated corrections",
                        "Re-run analysis after applying fixes"
                    ]
                }
                
                return audit_results
            else:
                return {"error": "42Crunch audit output not generated"}
                
        finally:
            # Cleanup
            if os.path.exists(temp_output_path):
                os.unlink(temp_output_path)
                
    except subprocess.TimeoutExpired:
        return {"error": "42Crunch audit timed out"}
    except Exception as e:
        return {"error": f"Analysis failed: {str(e)}"}

@tool
def autofix_spec_issues(
    spec_path: str,
    audit_report_path: str = "",
    output_path: str = "",
    max_iterations: int = 3
) -> dict:
    """
    Auto-fix OpenAPI specification issues using LLM
    
    Args:
        spec_path: Path to OpenAPI specification
        audit_report_path: Path to 42Crunch audit report (optional)
        output_path: Output path for fixed specification
        max_iterations: Maximum fix iterations
        
    Returns:
        dict: Fix results and recommendations
    """
    try:
        # Import the autofix script functions
        import sys
        sys.path.append(str(Path(__file__).parent.parent / "tools"))
        
        from autofix_from_reports import llm_fix_with_iterations, load_json, read_text, write_text
        
        # Read input files
        original_yaml = read_text(spec_path)
        
        # Load audit report if provided
        crunch_json = {}
        if audit_report_path and os.path.exists(audit_report_path):
            crunch_json = load_json(audit_report_path)
        
        # Apply fixes
        fixed_yaml = llm_fix_with_iterations(
            original_yaml,
            {},  # No Spectral report for now
            crunch_json,
            max_iterations
        )
        
        # Save fixed specification
        if not output_path:
            output_path = spec_path.replace('.yaml', '-fixed.yaml')
        
        write_text(output_path, fixed_yaml)
        
        return {
            "success": True,
            "fixed_spec_path": output_path,
            "iterations_applied": max_iterations,
            "recommendations": [
                "Review the fixed specification carefully",
                "Re-run 42Crunch analysis to verify improvements",
                "Test the API specification with real implementations"
            ]
        }
        
    except Exception as e:
        return {"error": f"Auto-fix failed: {str(e)}"}

@tool
def generate_docs(
    spec_path: str,
    format: str = "markdown",
    use_azure_openai: bool = True
) -> dict:
    """
    Generate API documentation from OpenAPI specification
    
    Args:
        spec_path: Path to OpenAPI specification
        format: Output format ("markdown" or "html")
        use_azure_openai: Use Azure OpenAI for generation
        
    Returns:
        dict: Generated documentation
    """
    try:
        # Read specification
        with open(spec_path, 'r') as f:
            spec_content = f.read()
        
        # Get documentation function URL
        docs_url = os.getenv('DOCS_FUNC_URL')
        docs_code = os.getenv('DOCS_FUNC_CODE')
        
        if not docs_url or not docs_code:
            return {
                "error": "Documentation function not configured",
                "suggestion": "Set DOCS_FUNC_URL and DOCS_FUNC_CODE environment variables"
            }
        
        # Call documentation function
        payload = {
            "format": format,
            "use_azure_openai": use_azure_openai,
            "openapi_yaml": spec_content
        }
        
        response = requests.post(
            f"{docs_url}?code={docs_code}",
            json=payload,
            timeout=120
        )
        response.raise_for_status()
        
        # Save documentation
        output_file = f"api-documentation.{format.replace('markdown', 'md')}"
        with open(output_file, 'w') as f:
            f.write(response.text)
        
        return {
            "success": True,
            "format": format,
            "output_file": output_file,
            "content": response.text
        }
        
    except Exception as e:
        return {"error": f"Documentation generation failed: {str(e)}"}

@tool
def workflow_status() -> dict:
    """Get status of the GenAI API workflow environment"""
    status = {
        "mcp_server": "running",
        "environment": {},
        "azure_functions": {},
        "tools_available": []
    }
    
    # Check environment variables
    env_vars = [
        "GEN_FUNC_URL", "GEN_FUNC_CODE", 
        "DOCS_FUNC_URL", "DOCS_FUNC_CODE",
        "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_ENDPOINT"
    ]
    
    for var in env_vars:
        status["environment"][var] = "configured" if os.getenv(var) else "missing"
    
    # Check Azure Functions
    if os.getenv("GEN_FUNC_URL"):
        status["azure_functions"]["generation"] = "available"
    if os.getenv("DOCS_FUNC_URL"):
        status["azure_functions"]["documentation"] = "available"
    
    # Check available tools
    tools = ["42c CLI", "Python autofix", "VS Code extension"]
    for tool in tools:
        if tool == "42c CLI":
            try:
                subprocess.run(["42c", "--version"], capture_output=True, check=True)
                status["tools_available"].append(tool)
            except:
                pass
        else:
            status["tools_available"].append(f"{tool} (assumed available)")
    
    return status

if __name__ == "__main__":
    print(f"🚀 Starting Enhanced MCP Server on {os.getenv('MCP_HOST', 'localhost')}:{os.getenv('MCP_PORT', 8000)}")
    print("📋 Available tools:")
    print("   • generate_openapi_secure - Generate secure API with 42Crunch")
    print("   • analyze_spec_with_42crunch - Security analysis")
    print("   • autofix_spec_issues - Automated issue fixes")
    print("   • generate_docs - API documentation")
    print("   • workflow_status - Environment status")
    
    mcp.run(host=os.getenv('MCP_HOST', 'localhost'), port=int(os.getenv('MCP_PORT', 8000)))
EOF

# Step 5: Start the MCP Server
echo "🎬 Step 5: Starting the MCP server..."
echo ""
echo "The MCP server will start with the following tools:"
echo "   🔧 generate_openapi_secure - Generate secure API specs"
echo "   🔍 analyze_spec_with_42crunch - Security analysis"
echo "   🛠️  autofix_spec_issues - Automated fixes"
echo "   📚 generate_docs - Documentation generation"
echo "   📊 workflow_status - Environment status"
echo ""
echo "🌐 Server will be available at: http://localhost:8000"
echo ""
echo "To connect from VS Code:"
echo "   1. Install an MCP client extension"
echo "   2. Configure server endpoint: http://localhost:8000"
echo "   3. Use the available tools for your workflow"
echo ""

# Run the enhanced server
python mcp_server_enhanced.py