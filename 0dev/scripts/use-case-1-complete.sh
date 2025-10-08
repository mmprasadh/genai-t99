# Install 42Crunch CLI if needed
if ! command -v 42c &> /dev/null; then
    echo "Installing 42Crunch CLI..."
    npm install -g @42crunch/api-security-audit
fi