#!/usr/bin/env python3
import os
from openai import AzureOpenAI

# Check environment
required = ['AZURE_OPENAI_API_KEY', 'AZURE_OPENAI_ENDPOINT', 'AZURE_OPENAI_DEPLOYMENT']
for var in required:
    if not os.getenv(var):
        print(f"❌ Missing: {var}")
        exit(1)

# Create client
try:
    client = AzureOpenAI(
        api_key=os.environ['AZURE_OPENAI_API_KEY'],
        azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
        api_version='2024-10-21'
    )
    print("✅ Client created successfully!")
    
    # Test API call
    response = client.chat.completions.create(
        model=os.environ['AZURE_OPENAI_DEPLOYMENT'],
        messages=[{"role": "user", "content": "Say hello"}],
        max_tokens=10
    )
    print(f"✅ API call successful: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"❌ Error: {e}")
# EOF