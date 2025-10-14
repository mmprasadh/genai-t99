#!/bin/bash
# fix_openai_error.sh
# Automated fix for OpenAI 'proxies' TypeError

set -euo pipefail

echo "🔧 OpenAI Library Error Fix Script"
echo "===================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check Python version
echo "🐍 Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f3)

echo "   Python $PYTHON_VERSION detected"

if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -eq 14 ]; then
    echo -e "${YELLOW}⚠️  Python 3.13 detected - this may cause compatibility issues${NC}"
    echo "   Recommended: Use Python 3.11 or 3.12"
    echo ""
    
    # Check if Python 3.11 is available
    if command -v python3.11 &> /dev/null; then
        echo -e "${GREEN}✅ Python 3.11 found!${NC}"
        echo ""
        read -p "Would you like to create a virtual environment with Python 3.11? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "Creating virtual environment with Python 3.11..."
            python3.11 -m venv venv-py311
            source venv-py311/bin/activate
            echo -e "${GREEN}✅ Virtual environment created and activated${NC}"
            PYTHON_CMD="python"
        fi
    else
        echo -e "${YELLOW}Python 3.11 not found. Install with:${NC}"
        echo "  macOS: brew install python@3.11"
        echo "  Linux: sudo apt-get install python3.11"
        echo ""
        PYTHON_CMD="python3"
    fi
elif [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 9 ]; then
    echo -e "${GREEN}✅ Python version compatible${NC}"
    PYTHON_CMD="python3"
else
    echo -e "${RED}❌ Python version too old (need 3.9+)${NC}"
    exit 1
fi

echo ""

# Fix the libraries
echo "📦 Fixing OpenAI library dependencies..."
echo ""

# Option 1: Try upgrading first
echo "Trying Solution 1: Upgrade to latest compatible versions..."
$PYTHON_CMD -m pip install --upgrade pip --quiet
$PYTHON_CMD -m pip install --upgrade openai==1.12.0 httpx==0.24.1 pyyaml --quiet

# Check if it worked
if $PYTHON_CMD -c "from openai import AzureOpenAI" 2>/dev/null; then
    echo -e "${GREEN}✅ Solution 1 successful!${NC}"
    SUCCESS=true
else
    echo -e "${YELLOW}⚠️  Solution 1 didn't work, trying Solution 2...${NC}"
    
    # Option 2: Force reinstall
    echo "Trying Solution 2: Force reinstall..."
    $PYTHON_CMD -m pip uninstall openai httpx -y --quiet 2>/dev/null || true
    $PYTHON_CMD -m pip install openai==1.12.0 httpx==0.24.1 pyyaml --quiet
    
    if $PYTHON_CMD -c "from openai import AzureOpenAI" 2>/dev/null; then
        echo -e "${GREEN}✅ Solution 2 successful!${NC}"
        SUCCESS=true
    else
        echo -e "${YELLOW}⚠️  Solution 2 didn't work, trying Solution 3...${NC}"
        
        # Option 3: Try latest versions
        echo "Trying Solution 3: Latest versions..."
        $PYTHON_CMD -m pip install --upgrade openai httpx pyyaml --quiet
        
        if $PYTHON_CMD -c "from openai import AzureOpenAI" 2>/dev/null; then
            echo -e "${GREEN}✅ Solution 3 successful!${NC}"
            SUCCESS=true
        else
            echo -e "${RED}❌ All automatic solutions failed${NC}"
            SUCCESS=false
        fi
    fi
fi

echo ""

# Verify installation
if [ "$SUCCESS" = true ]; then
    echo "✅ Verifying installation..."
    
    OPENAI_VERSION=$($PYTHON_CMD -c "import openai; print(openai.__version__)" 2>/dev/null || echo "unknown")
    HTTPX_VERSION=$($PYTHON_CMD -c "import httpx; print(httpx.__version__)" 2>/dev/null || echo "unknown")
    
    echo "   OpenAI: $OPENAI_VERSION"
    echo "   httpx: $HTTPX_VERSION"
    echo ""
    
    # Test client creation
    echo "🧪 Testing OpenAI client creation..."
    
    if [ -n "${AZURE_OPENAI_API_KEY:-}" ]; then
        TEST_RESULT=$($PYTHON_CMD -c "
from openai import AzureOpenAI
import os
try:
    client = AzureOpenAI(
        api_key=os.environ['AZURE_OPENAI_API_KEY'],
        azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
        api_version='2024-10-21'
    )
    print('SUCCESS')
except Exception as e:
    print(f'FAILED: {e}')
" 2>&1)
        
        if [[ $TEST_RESULT == "SUCCESS" ]]; then
            echo -e "${GREEN}✅ OpenAI client test PASSED!${NC}"
            echo ""
            echo "🎉 Everything is working correctly!"
        else
            echo -e "${YELLOW}⚠️  Client creation test failed:${NC}"
            echo "   $TEST_RESULT"
            echo ""
            echo "   Check your environment variables:"
            echo "   - AZURE_OPENAI_API_KEY"
            echo "   - AZURE_OPENAI_ENDPOINT"
            echo "   - AZURE_OPENAI_DEPLOYMENT"
        fi
    else
        echo -e "${YELLOW}⚠️  Skipping client test - environment variables not set${NC}"
        echo "   Set these variables to test:"
        echo "   export AZURE_OPENAI_API_KEY='your-key'"
        echo "   export AZURE_OPENAI_ENDPOINT='your-endpoint'"
        echo "   export AZURE_OPENAI_DEPLOYMENT='your-deployment'"
    fi
else
    echo ""
    echo -e "${RED}❌ Automatic fix failed${NC}"
    echo ""
    echo "Manual fix required:"
    echo "1. Check your Python version: $PYTHON_VERSION"
    echo "2. Create a virtual environment with Python 3.11:"
    echo "   python3.11 -m venv venv"
    echo "   source venv/bin/activate"
    echo "3. Install specific versions:"
    echo "   pip install openai==1.12.0 httpx==0.24.1 pyyaml"
    echo ""
    echo "Or run the diagnostic tool:"
    echo "   python3 diagnose_openai.py"
    exit 1
fi

echo ""
echo "===================================="
echo "✅ Fix Complete!"
echo "===================================="
echo ""
echo "📋 Next steps:"
echo "  1. Test with: python3 generate_api_spec_fixed.py \"Test API\""
echo "  2. Or run diagnostic: python3 diagnose_openai.py"
echo ""

if [ -n "${VIRTUAL_ENV:-}" ]; then
    echo -e "${GREEN}Note: You're in a virtual environment${NC}"
    echo "To activate it again later: source $VIRTUAL_ENV/bin/activate"
fi
echo "===================================="
# End of script