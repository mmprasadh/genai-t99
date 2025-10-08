#!/bin/bash
# vs-code-42crunch-workflow.sh
# Complete Use Case 1 workflow using VS Code + MCP + AutoFix

set -euo pipefail

echo "🎯 Use Case 1: VS Code + 42Crunch + MCP + AutoFix Workflow"
echo "=========================================================="

# Configuration
WORKING_DIR="use-case-1-vscode"
API_PROMPT="Create a comprehensive Banking API with account management, transactions, payment processing, and security features. Include proper authentication, authorization, and audit trails."
TARGET_SCORE=80
MAX_ITERATIONS=3

# Step 1: Setup Working Directory
echo "📁 Step 1: Setting up working directory..."
mkdir -p "$WORKING_DIR"
cd "$WORKING_DIR"

# Step 2: Start MCP Server
echo "🚀 Step 2: Starting MCP Server..."
echo "Please start the MCP server in a separate terminal:"
echo "   cd ../mcp"
echo "   python -m venv .venv"
echo "   source .venv/bin/activate"
echo "   pip install -r requirements.txt"
echo "   python orchestrator_server.py"
echo ""
read -p "Press Enter when MCP server is running..."

# Step 3: Generate Initial API Spec via MCP
echo "📝 Step 3: Generate initial API specification..."
cat > generate_api_mcp.py << 'EOF'
#!/usr/bin/env python3
import json
import requests
import sys

def call_mcp_server(method, params):
    """Call MCP server endpoint"""
    try:
        # Adjust URL based on your MCP server configuration
        response = requests.post('http://localhost:8000/mcp', json={
            "method": method,
            "params": params
        })
        return response.json()
    except Exception as e:
        print(f"Error calling MCP server: {e}")
        return None

def main():
    prompt = sys.argv[1] if len(sys.argv) > 1 else "Create a simple API"
    
    print("Generating API specification via MCP...")
    result = call_mcp_server("generate_openapi", {
        "prompt": prompt,
        "use_azure_openai": True
    })
    
    if result and "openapi_spec" in result:
        with open("initial-api-spec.yaml", "w") as f:
            f.write(result["openapi_spec"])
        print("✅ Initial API spec saved to: initial-api-spec.yaml")
    else:
        print("❌ Failed to generate API spec via MCP")
        sys.exit(1)

if __name__ == "__main__":
    main()
EOF

python generate_api_mcp.py "$API_PROMPT" || {
    echo "❌ MCP generation failed. Falling back to function endpoint..."
    # Fallback to Azure Function if available
    if [ -f "../testing/.endpoints" ]; then
        source ../testing/.endpoints
        curl -X POST "${GEN_FUNC_URL}?code=${GEN_FUNC_CODE}" \
            -H "Content-Type: application/json" \
            -d "{\"prompt_override\": \"$API_PROMPT\", \"use_azure_openai\": true, \"use_42crunch\": false}" \
            | jq -r '.openapi_spec // .text' > initial-api-spec.yaml
    else
        echo "No fallback available. Please ensure MCP server is running."
        exit 1
    fi
}

# Step 4: VS Code 42Crunch Analysis
echo ""
echo "🔍 Step 4: Run 42Crunch analysis in VS Code"
echo "=========================================="
echo "1. Open VS Code in this directory: code ."
echo "2. Open the file: initial-api-spec.yaml"
echo "3. Run 42Crunch Security Audit (Ctrl+Shift+P → '42Crunch: Audit')"
echo "4. Review the Security Audit Report in VS Code"
echo "5. Save the audit report as: 42crunch-audit-report.json"
echo ""
echo "📍 Current directory: $(pwd)"
echo "📄 API spec file: initial-api-spec.yaml"
echo ""
read -p "Press Enter when you've completed the 42Crunch analysis and saved the report..."

# Verify audit report exists
if [ ! -f "42crunch-audit-report.json" ]; then
    echo "❌ 42Crunch audit report not found!"
    echo "Please save the audit report as: 42crunch-audit-report.json"
    exit 1
fi

# Step 5: Auto-fix using the tools script
echo ""
echo "🔧 Step 5: Running auto-fix based on 42Crunch feedback..."

# Copy the autofix script to working directory
cp ../tools/autofix_from_reports.py ./

# Set up Python environment for autofix
echo "Setting up Python environment for auto-fix..."
python3 -m venv autofix_env
source autofix_env/bin/activate
pip install openai anthropic pyyaml requests openapi-spec-validator

# Run iterative auto-fix
CURRENT_SPEC="initial-api-spec.yaml"
CURRENT_ITERATION=0

while [ $CURRENT_ITERATION -lt $MAX_ITERATIONS ]; do
    CURRENT_ITERATION=$((CURRENT_ITERATION + 1))
    echo ""
    echo "🔄 Auto-fix iteration $CURRENT_ITERATION/$MAX_ITERATIONS..."
    
    # Run auto-fix
    FIXED_SPEC="fixed-api-spec-iter${CURRENT_ITERATION}.yaml"
    
    python autofix_from_reports.py \
        "$CURRENT_SPEC" \
        "" \
        "42crunch-audit-report.json" \
        "$FIXED_SPEC" \
        --max-iterations 1
    
    if [ -f "$FIXED_SPEC" ]; then
        echo "✅ Fixed spec generated: $FIXED_SPEC"
        CURRENT_SPEC="$FIXED_SPEC"
        
        # Optional: Run 42Crunch audit on fixed spec
        echo ""
        echo "🔍 Re-analyzing fixed specification..."
        echo "Please run 42Crunch audit on: $FIXED_SPEC in VS Code"
        echo "Save the new report as: 42crunch-audit-iter${CURRENT_ITERATION}.json"
        read -p "Press Enter to continue or Ctrl+C to stop..."
        
        # Check if new report exists and get score
        if [ -f "42crunch-audit-iter${CURRENT_ITERATION}.json" ]; then
            CURRENT_SCORE=$(python3 -c "
import json
try:
    with open('42crunch-audit-iter${CURRENT_ITERATION}.json', 'r') as f:
        data = json.load(f)
    print(data.get('score', 0))
except:
    print(0)
")
            echo "Current security score: $CURRENT_SCORE/100"
            
            if [ "$CURRENT_SCORE" -ge "$TARGET_SCORE" ]; then
                echo "🎉 Target score achieved! ($CURRENT_SCORE >= $TARGET_SCORE)"
                break
            fi
        fi
    else
        echo "⚠️ Auto-fix failed for iteration $CURRENT_ITERATION"
        break
    fi
done

# Step 6: Generate Documentation
echo ""
echo "📚 Step 6: Generating documentation..."
FINAL_SPEC="$CURRENT_SPEC"

# Generate docs via MCP if available, otherwise fallback
cat > generate_docs_mcp.py << 'EOF'
#!/usr/bin/env python3
import json
import requests
import sys
import yaml

def call_mcp_server(method, params):
    try:
        response = requests.post('http://localhost:8000/mcp', json={
            "method": method,
            "params": params
        })
        return response.json()
    except Exception as e:
        print(f"Error calling MCP server: {e}")
        return None

def main():
    spec_file = sys.argv[1] if len(sys.argv) > 1 else "initial-api-spec.yaml"
    
    # Read the spec file
    with open(spec_file, 'r') as f:
        spec_content = f.read()
    
    print(f"Generating documentation for: {spec_file}")
    
    # Generate Markdown docs
    result = call_mcp_server("generate_docs_md", {
        "yaml_text": spec_content,
        "use_azure_openai": True
    })
    
    if result:
        with open("api-documentation.md", "w") as f:
            f.write(result.get("text", ""))
        print("✅ Markdown documentation saved to: api-documentation.md")
    
    # Generate HTML docs
    result = call_mcp_server("generate_docs_html", {
        "yaml_text": spec_content,
        "use_azure_openai": True
    })
    
    if result:
        with open("api-documentation.html", "w") as f:
            f.write(result.get("text", ""))
        print("✅ HTML documentation saved to: api-documentation.html")

if __name__ == "__main__":
    main()
EOF

python generate_docs_mcp.py "$FINAL_SPEC" || echo "⚠️ Documentation generation via MCP failed"

# Step 7: Summary Report
echo ""
echo "🎉 Use Case 1 Complete - VS Code Workflow"
echo "=========================================="
echo ""
echo "📊 Results:"
echo "   📄 Final API Spec: $FINAL_SPEC"
echo "   🔄 Iterations Completed: $CURRENT_ITERATION"
echo "   📚 Documentation: api-documentation.md, api-documentation.html"
echo ""
echo "📁 Generated Files:"
ls -la *.yaml *.json *.md *.html 2>/dev/null || echo "   (Check directory for generated files)"
echo ""
echo "🎯 Workflow Summary:"
echo "   1. ✅ Generated initial API spec via MCP"
echo "   2. ✅ Analyzed security with 42Crunch in VS Code"
echo "   3. ✅ Applied auto-fixes based on 42Crunch feedback"
echo "   4. ✅ Generated comprehensive documentation"
echo ""
echo "💡 Next Steps:"
echo "   • Review the final API specification"
echo "   • Deploy to API Management if satisfied"
echo "   • Use the documentation for developer onboarding"
echo ""
echo "🔗 Files ready for review:"
echo "   code . # Open current directory in VS Code"